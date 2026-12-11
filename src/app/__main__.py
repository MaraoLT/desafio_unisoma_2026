"""Ponto de entrada do aplicativo Desktop — Desafio UniSoma 2026.

Executa um servidor WSGI local em memória (Bottle + PyWebView WebView2 nativo)
que funciona 100% offline tanto via código-fonte Python quanto empacotado em .exe.
"""

from __future__ import annotations

import io
import json
import os
from pathlib import Path
import shutil
from socketserver import ThreadingMixIn
import sys
import tempfile
import threading
from typing import Any, Optional
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

if sys.platform == "win32" and getattr(sys, "frozen", False):
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")


def _get_bundle_root() -> Path:
    """Retorna a raiz onde os recursos estáticos foram empacotados (suporta PyInstaller _MEIPASS)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(getattr(sys, "_MEIPASS")).resolve()
    return Path(__file__).resolve().parent.parent.parent


BUNDLE_ROOT = _get_bundle_root()
if str(BUNDLE_ROOT) not in sys.path:
    sys.path.insert(0, str(BUNDLE_ROOT))

import bottle
import webview

from src.app.server import AppBackend


def _find_app_icon() -> Optional[Path]:
    """Localiza o arquivo .ico oficial do Aloca ABC / ABC Aprendiz."""
    candidates = [
        BUNDLE_ROOT / "src" / "app" / "images" / "app_icon.ico",
        BUNDLE_ROOT / "src" / "app" / "static" / "favicon.ico",
        Path.cwd() / "src" / "app" / "images" / "app_icon.ico",
        Path.cwd() / "src" / "app" / "static" / "favicon.ico",
    ]
    for cand in candidates:
        if cand.exists() and cand.is_file():
            return cand
    return None


def _resolve_manual_pdf_path() -> Path:
    """Localiza o arquivo PDF do Manual de Uso (ou gera um sob demanda como fallback)."""
    candidates: list[Path] = [
        Path.cwd().resolve() / "docs" / "Tutorial_Uso_Ferramenta.pdf",
    ]
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        candidates.append(exe_dir / "docs" / "Tutorial_Uso_Ferramenta.pdf")
        candidates.append(exe_dir / "Tutorial_Uso_Ferramenta.pdf")

    candidates.append(BUNDLE_ROOT / "docs" / "Tutorial_Uso_Ferramenta.pdf")
    candidates.append(BUNDLE_ROOT / "Tutorial_Uso_Ferramenta.pdf")

    for cand in candidates:
        if cand.exists() and cand.is_file() and cand.stat().st_size > 100:
            return cand

    # Fallback: gera dinamicamente em diretório temporário caso o PDF não esteja empacotado
    from src.app.tutorial_pdf import build_tutorial_pdf

    fallback_path = Path(tempfile.gettempdir()) / "Manual_Uso_AlocaABC.pdf"
    return build_tutorial_pdf(fallback_path)


def _find_initial_excel() -> Optional[Path]:
    """Procura uma planilha inicial no diretório de execução ou no pacote de exemplo."""
    candidates: list[Path] = []
    cwd = Path.cwd().resolve()
    candidates.append(cwd / "instances" / "public" / "instancia_2.xlsx")
    candidates.append(cwd / "instances" / "public" / "instancia_1.xlsx")

    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        candidates.append(exe_dir / "instancia_2.xlsx")
        candidates.append(exe_dir / "instancia_1.xlsx")
        candidates.append(exe_dir.parent.parent / "instances" / "public" / "instancia_2.xlsx")
        candidates.append(exe_dir.parent.parent / "instances" / "public" / "instancia_1.xlsx")

    candidates.append(BUNDLE_ROOT / "instances" / "public" / "instancia_2.xlsx")
    candidates.append(BUNDLE_ROOT / "instances" / "public" / "instancia_1.xlsx")

    for cand in candidates:
        if cand.exists() and cand.is_file():
            # Se vier de dentro de _internal (_MEIPASS), não marca current_filepath lá dentro
            return cand
    return None


def create_wsgi_app(backend: AppBackend, window_holder: dict[str, Any]) -> bottle.Bottle:
    """Cria a aplicação web local servida internamente para a janela nativa."""
    app = bottle.Bottle()
    static_dir = BUNDLE_ROOT / "src" / "app" / "static"

    def _read_json() -> dict[str, Any]:
        raw = bottle.request.body.read()
        if not raw:
            return {}
        return json.loads(raw.decode("utf-8"))

    def _json_resp(payload: dict[str, Any]) -> str:
        bottle.response.content_type = "application/json; charset=utf-8"
        return json.dumps(payload, ensure_ascii=False)

    @app.get("/")
    def index():
        return bottle.static_file("index.html", root=str(static_dir))

    @app.get("/style.css")
    def stylesheet():
        return bottle.static_file("style.css", root=str(static_dir))

    @app.get("/tabulator.min.css")
    def tabulator_css():
        return bottle.static_file("tabulator.min.css", root=str(static_dir), mimetype="text/css")

    @app.get("/tabulator.min.js")
    def tabulator_js():
        return bottle.static_file("tabulator.min.js", root=str(static_dir), mimetype="application/javascript")

    @app.get("/favicon.ico")
    def favicon():
        return bottle.static_file("favicon.ico", root=str(static_dir), mimetype="image/x-icon")

    @app.get("/js/<filepath:path>")
    def js_static(filepath: str):
        return bottle.static_file(filepath, root=str(static_dir / "js"), mimetype="application/javascript")

    @app.post("/api/init")
    def api_init():
        body = _read_json()
        allow_integral_param = body.get("allow_integral")
        if allow_integral_param is not None:
            backend.last_allow_integral = bool(allow_integral_param)
        allow_unallocated_param = body.get("allow_unallocated")
        if allow_unallocated_param is not None:
            backend.last_allow_unallocated = bool(allow_unallocated_param)

        if backend.sheets_data:
            val_res = backend.validate_data(allow_integral=backend.last_allow_integral)
            res = backend.get_sheet_page(backend.active_sheet, page=1, search_query="")
            res["summary"] = val_res.get("summary") if val_res.get("success") else backend.last_summary
            if backend.current_filepath:
                res["filename"] = backend.current_filepath.name
                res["filepath"] = str(backend.current_filepath)
            else:
                res["filename"] = "Planilha sem título"
                res["filepath"] = "Nova planilha — clique em 'Abrir Planilha' ou 'Salvar'"
            return _json_resp(res)

        # Inicia com planilha vazia estilo Excel/Sheets (linha de cabeçalho padrão + linhas em branco)
        empty_rows = [["", "", ""] for _ in range(35)]
        backend.sheets_data = {
            "Alunos": [["Nome", "Sexo", "Disponibilidade"]] + empty_rows,
            "Turmas": [
                ["Recursos", "Quantidade"],
                ["turmas_manha", ""],
                ["turmas_tarde", ""],
                ["vagas_manha", ""],
                ["vagas_tarde", ""],
            ] + [["", ""] for _ in range(25)],
        }
        backend.active_sheet = "Alunos"
        backend.current_filepath = None
        backend.dirty = False

        res = backend.get_sheet_page("Alunos", page=1, search_query="")
        res["filename"] = "Planilha sem título"
        res["filepath"] = "Nova planilha — clique em 'Abrir Planilha' para carregar seus dados"
        return _json_resp(res)


    @app.post("/api/get_page")
    def api_get_page():
        body = _read_json()
        return _json_resp(
            backend.get_sheet_page(
                sheet_name=str(body.get("sheet_name", backend.active_sheet)),
                page=int(body.get("page", 1)),
                search_query=str(body.get("search_query", "")),
            )
        )

    @app.post("/api/jump_row")
    def api_jump_row():
        body = _read_json()
        return _json_resp(
            backend.jump_to_row(
                sheet_name=str(body.get("sheet_name", "Alunos")),
                excel_row=int(body.get("excel_row", 2)),
            )
        )

    @app.post("/api/update_cell")
    def api_update_cell():
        body = _read_json()
        return _json_resp(
            backend.update_cell(
                sheet_name=str(body.get("sheet_name", backend.active_sheet)),
                mat_idx=int(body.get("mat_idx", 0)),
                col=int(body.get("col", 0)),
                value=str(body.get("value", "")),
            )
        )

    @app.post("/api/update_cells")
    def api_update_cells():
        body = _read_json()
        updates = body.get("updates", [])
        return _json_resp(
            backend.update_cells(
                sheet_name=str(body.get("sheet_name", backend.active_sheet)),
                updates=updates if isinstance(updates, list) else [],
            )
        )

    @app.post("/api/add_row")
    def api_add_row():
        body = _read_json()
        after_row = body.get("after_row")
        return _json_resp(
            backend.add_row(
                sheet_name=str(body.get("sheet_name", backend.active_sheet)),
                after_row=int(after_row) if after_row is not None and str(after_row).isdigit() else None,
            )
        )

    @app.post("/api/add_column")
    def api_add_column():
        body = _read_json()
        after_col = body.get("after_col")
        return _json_resp(
            backend.add_column(
                sheet_name=str(body.get("sheet_name", backend.active_sheet)),
                after_col=int(after_col) if after_col is not None and str(after_col).isdigit() else None,
            )
        )

    @app.post("/api/set_col_width")
    def api_set_col_width():
        body = _read_json()
        sheet_name = str(body.get("sheet_name", backend.active_sheet))
        field = str(body.get("field", ""))
        width = int(body.get("width", 0))
        return _json_resp(backend.set_column_width(sheet_name, field, width))

    @app.post("/api/undo")
    def api_undo():
        return _json_resp(backend.undo())

    @app.post("/api/redo")
    def api_redo():
        return _json_resp(backend.redo())

    @app.post("/api/delete_row")
    def api_delete_row():
        body = _read_json()
        mat_indices_raw = body.get("mat_indices")
        mat_indices = [int(x) for x in mat_indices_raw if str(x).isdigit()] if isinstance(mat_indices_raw, list) else None
        return _json_resp(
            backend.delete_row(
                sheet_name=str(body.get("sheet_name", backend.active_sheet)),
                mat_idx=int(body.get("mat_idx", -1)),
                mat_indices=mat_indices,
                page=int(body.get("page", 1)),
                search_query=str(body.get("search_query", "")),
            )
        )

    @app.post("/api/resolve_issue")
    def api_resolve_issue():
        body = _read_json()
        return _json_resp(
            backend.resolve_issue(
                action=str(body.get("action", "")),
                issue_type=str(body.get("issue_type", "")),
                target_rows=[int(x) for x in body.get("target_rows", []) if str(x).isdigit()],
                extra=body.get("extra", {}),
            )
        )

    @app.post("/api/open_dialog")
    def api_open_dialog():
        win = window_holder.get("win")
        if win is None:
            return _json_resp({"success": False, "error": "Janela não inicializada."})

        start_dir = str(backend.current_filepath.parent) if backend.current_filepath else ""
        selected = win.create_file_dialog(
            webview.FileDialog.OPEN,
            directory=start_dir,
            allow_multiple=False,
            file_types=("Planilhas Excel (*.xlsx)",),
        )
        if not selected:
            return _json_resp({"cancelled": True})

        body = _read_json()
        allow_integral_param = body.get("allow_integral")
        allow_integral: Optional[bool] = (
            bool(allow_integral_param) if allow_integral_param is not None else None
        )
        chosen_path = selected[0] if isinstance(selected, (list, tuple)) else str(selected)
        return _json_resp(backend.load_excel(chosen_path, allow_integral=allow_integral))

    @app.post("/api/set_options")
    def api_set_options():
        body = _read_json()
        allow_integral = bool(body.get("allow_integral", True))
        allow_unallocated = bool(body.get("allow_unallocated", False))
        backend.last_allow_integral = allow_integral
        backend.last_allow_unallocated = allow_unallocated

        val_res = backend.validate_data(allow_integral=allow_integral)
        summary = val_res.get("summary") if val_res.get("success") else backend.last_summary

        sheet_name = body.get("sheet_name") or backend.active_sheet
        page = int(body.get("page", 1))
        search_query = str(body.get("search_query", ""))
        page_payload = backend.get_sheet_page(sheet_name, page=page, search_query=search_query)

        return _json_resp({
            **page_payload,
            "success": True,
            "summary": summary,
        })

    @app.post("/api/save_excel")
    def api_save_excel():
        body = _read_json()
        target_str: Optional[str] = None

        # Sempre abre a caixa de diálogo para perguntar o local e o nome do arquivo
        win = window_holder.get("win")
        if win is None:
            return _json_resp({"success": False, "error": "Janela não inicializada."})
        start_dir = str(backend.current_filepath.parent) if backend.current_filepath else ""
        default_name = (
            backend.current_filepath.name if backend.current_filepath else "AlocaABC.xlsx"
        )
        selected = win.create_file_dialog(
            webview.FileDialog.SAVE,
            directory=start_dir,
            save_filename=default_name,
            file_types=("Planilhas Excel (*.xlsx)",),
        )
        if not selected:
            return _json_resp({"cancelled": True})
        target_str = selected[0] if isinstance(selected, (list, tuple)) else str(selected)
        if not target_str.lower().endswith(".xlsx"):
            target_str += ".xlsx"

        return _json_resp(backend.save_excel(save_as_path=target_str))

    @app.post("/api/run_ensalamento")
    def api_run_ensalamento():
        body = _read_json()
        return _json_resp(
            backend.run_ensalamento(
                allow_integral=bool(body.get("allow_integral", True)),
                allow_unallocated=bool(body.get("allow_unallocated", True)),
            )
        )

    @app.post("/api/export_pdf_dialog")
    def api_export_pdf_dialog():
        body = _read_json()
        allow_unallocated_param = body.get("allow_unallocated")
        allow_unallocated: Optional[bool] = (
            bool(allow_unallocated_param) if allow_unallocated_param is not None else None
        )

        win = window_holder.get("win")
        if win is None:
            return _json_resp({"success": False, "error": "Janela não inicializada."})

        stem = backend.current_filepath.stem if backend.current_filepath else "AlocaABC"
        default_pdf = f"Turmas_{stem}.pdf"
        start_dir = str(backend.current_filepath.parent) if backend.current_filepath else ""

        selected = win.create_file_dialog(
            webview.FileDialog.SAVE,
            directory=start_dir,
            save_filename=default_pdf,
            file_types=("Documento PDF (*.pdf)",),
        )
        if not selected:
            return _json_resp({"cancelled": True})

        pdf_target = selected[0] if isinstance(selected, (list, tuple)) else str(selected)
        if not pdf_target.lower().endswith(".pdf"):
            pdf_target += ".pdf"

        return _json_resp(backend.export_pdf(pdf_target, allow_unallocated=allow_unallocated))

    @app.post("/api/export_dashboard_report_dialog")
    def api_export_dashboard_report_dialog():
        win = window_holder.get("win")
        if win is None:
            return _json_resp({"success": False, "error": "Janela não inicializada."})

        stem = backend.current_filepath.stem if backend.current_filepath else "AlocaABC"
        default_pdf = f"Relatorio_Distribuicao_{stem}.pdf"
        start_dir = str(backend.current_filepath.parent) if backend.current_filepath else ""

        selected = win.create_file_dialog(
            webview.FileDialog.SAVE,
            directory=start_dir,
            save_filename=default_pdf,
            file_types=("Documento PDF (*.pdf)",),
        )
        if not selected:
            return _json_resp({"cancelled": True})

        pdf_target = selected[0] if isinstance(selected, (list, tuple)) else str(selected)
        if not pdf_target.lower().endswith(".pdf"):
            pdf_target += ".pdf"

        return _json_resp(backend.export_dashboard_report(pdf_target))

    @app.post("/api/ask")
    def api_ask():
        body = _read_json()
        prompt = str(body.get("prompt", ""))
        return _json_resp({"answer": backend.ask_assistant(prompt)})

    @app.get("/manual.pdf")
    def manual_pdf():
        pdf_path = _resolve_manual_pdf_path()
        bottle.response.content_type = "application/pdf"
        bottle.response.set_header("Content-Disposition", 'inline; filename="Manual_Uso_AlocaABC.pdf"')
        bottle.response.set_header("Cache-Control", "no-store, no-cache, must-revalidate")
        return pdf_path.read_bytes()

    @app.post("/api/save_manual_dialog")
    def api_save_manual_dialog():
        win = window_holder.get("win")
        if win is None:
            return _json_resp({"success": False, "error": "Janela não inicializada."})

        start_dir = str(backend.current_filepath.parent) if backend.current_filepath else ""
        selected = win.create_file_dialog(
            webview.FileDialog.SAVE,
            directory=start_dir,
            save_filename="Manual_Uso_AlocaABC.pdf",
            file_types=("Documento PDF (*.pdf)",),
        )
        if not selected:
            return _json_resp({"cancelled": True})

        pdf_target = selected[0] if isinstance(selected, (list, tuple)) else str(selected)
        if not pdf_target.lower().endswith(".pdf"):
            pdf_target += ".pdf"

        try:
            src_pdf = _resolve_manual_pdf_path()
            shutil.copy2(src_pdf, pdf_target)
            return _json_resp({"success": True, "pdf_path": pdf_target})
        except Exception as exc:
            return _json_resp({"success": False, "error": f"Erro ao salvar cópia do manual: {exc}"})

    @app.post("/api/confirm_close")
    def api_confirm_close():
        window_holder["force_close"] = True
        win = window_holder.get("win")
        if win is not None:
            threading.Timer(0.05, win.destroy).start()
        return _json_resp({"success": True})

    @app.route("/api/tutorial_status", method=["GET", "POST"])
    def api_tutorial_status():
        if bottle.request.method == "GET":
            return _json_resp(backend.get_tutorial_status())
        body = _read_json()
        if isinstance(body, dict):
            if "seen" in body:
                return _json_resp(backend.set_tutorial_status(bool(body["seen"])))
            if body.get("action") in ("get", "status"):
                return _json_resp(backend.get_tutorial_status())
        seen_query = bottle.request.query.get("seen")
        if seen_query is not None:
            return _json_resp(backend.set_tutorial_status(seen_query.lower() in ("true", "1", "yes")))
        return _json_resp(backend.get_tutorial_status())

    return app



class _QuietWSGIHandler(WSGIRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        pass


class _ThreadedWSGIServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True


def start_local_http_server(wsgi_app: bottle.Bottle) -> tuple[str, _ThreadedWSGIServer]:
    """Inicia um servidor HTTP local (127.0.0.1) em porta livre já pronta para conexões."""
    httpd = make_server(
        "127.0.0.1",
        0,
        wsgi_app,
        server_class=_ThreadedWSGIServer,
        handler_class=_QuietWSGIHandler,
    )
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return f"http://127.0.0.1:{port}/", httpd


def _wsgi_call(
    wsgi_app: bottle.Bottle,
    method: str,
    path: str,
    payload: Optional[dict[str, Any]] = None,
) -> tuple[str, bytes]:
    """Executa uma requisição WSGI em memória para autoverificação."""
    raw_body = json.dumps(payload).encode("utf-8") if payload is not None else b""
    status_holder: list[str] = ["200 OK"]

    def _start_response(status: str, headers: list[tuple[str, str]], exc_info: Any = None) -> Any:
        status_holder[0] = status
        return lambda _b: None

    environ = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "QUERY_STRING": "",
        "SERVER_NAME": "127.0.0.1",
        "SERVER_PORT": "80",
        "SERVER_PROTOCOL": "HTTP/1.1",
        "wsgi.version": (1, 0),
        "wsgi.url_scheme": "http",
        "wsgi.input": io.BytesIO(raw_body),
        "wsgi.errors": sys.stderr,
        "wsgi.multithread": True,
        "wsgi.multiprocess": False,
        "wsgi.run_once": False,
        "CONTENT_LENGTH": str(len(raw_body)),
        "CONTENT_TYPE": "application/json" if payload is not None else "text/plain",
    }
    chunks = list(wsgi_app(environ, _start_response))
    return status_holder[0], b"".join(chunks)


def _run_self_test(out_json_path: str) -> int:
    """Executa autoverificação ponta a ponta (WSGI + Excel + Solver CBC + PDF + Chat) sem abrir GUI."""
    report: dict[str, Any] = {"ok": False, "bundle_root": str(BUNDLE_ROOT)}
    httpd: Optional[_ThreadedWSGIServer] = None
    try:
        static_dir = BUNDLE_ROOT / "src" / "app" / "static"
        report["index_exists"] = (static_dir / "index.html").is_file()
        report["css_exists"] = (static_dir / "style.css").is_file()
        assert report["index_exists"] and report["css_exists"], f"Arquivos estáticos ausentes em {static_dir}"

        # Verifica inicialização das DLLs nativas WinForms + WebView2 (EdgeChromium) no Windows
        if sys.platform == "win32":
            import webview.platforms.winforms  # noqa: F401
            import webview.platforms.edgechromium  # noqa: F401
            report["webview_edgechromium_ok"] = True

        backend = AppBackend()
        wsgi_app = create_wsgi_app(backend, {})
        base_url, httpd = start_local_http_server(wsgi_app)
        report["base_url"] = base_url

        # 1. Verifica rotas estáticas (index.html, style.css e Tabulator)
        st_idx, body_idx = _wsgi_call(wsgi_app, "GET", "/")
        assert st_idx.startswith("200") and b"<!DOCTYPE html>" in body_idx, f"Falha em GET /: {st_idx}"
        st_css, body_css = _wsgi_call(wsgi_app, "GET", "/style.css")
        assert st_css.startswith("200") and b"--green" in body_css, f"Falha em GET /style.css: {st_css}"
        st_tcss, body_tcss = _wsgi_call(wsgi_app, "GET", "/tabulator.min.css")
        assert st_tcss.startswith("200") and b"tabulator" in body_tcss, f"Falha em GET /tabulator.min.css: {st_tcss}"
        st_tjs, body_tjs = _wsgi_call(wsgi_app, "GET", "/tabulator.min.js")
        assert st_tjs.startswith("200") and b"Tabulator" in body_tjs, f"Falha em GET /tabulator.min.js: {st_tjs}"
        report["tabulator_bundled"] = True

        st_ico, body_ico = _wsgi_call(wsgi_app, "GET", "/favicon.ico")
        assert st_ico.startswith("200") and len(body_ico) > 1000, f"Falha em GET /favicon.ico: {st_ico}"
        report["favicon_ok"] = True

        def _post(path: str, data: dict[str, Any]) -> dict[str, Any]:
            st, raw = _wsgi_call(wsgi_app, "POST", path, data)
            assert st.startswith("200"), f"HTTP {st} em {path}"
            return json.loads(raw.decode("utf-8"))

        # 2. Inicializa planilha vazia
        init_res = _post("/api/init", {})
        assert init_res.get("success") is True, f"Falha em /api/init: {init_res}"
        report["initial_filename"] = init_res.get("filename")

        # Carrega exemplo para testar solver e exportação no self-test
        init_xlsx = _find_initial_excel()
        if init_xlsx:
            backend.load_excel(str(init_xlsx))

        # 3. Testa edição individual e em lote, adição de linha/coluna, exclusão e desfazer/refazer
        upd_res = _post("/api/update_cell", {"sheet_name": "Alunos", "mat_idx": 1, "col": 2, "value": "Manhã"})
        assert upd_res.get("success") is True, f"Falha em /api/update_cell: {upd_res}"
        batch_res = _post(
            "/api/update_cells",
            {
                "sheet_name": "Alunos",
                "updates": [
                    {"mat_idx": 1, "col": 2, "value": "Tarde"},
                    {"mat_idx": 2, "col": 2, "value": "Manhã"},
                ],
            },
        )
        assert batch_res.get("success") is True and "flagged_rows" in batch_res, f"Falha em /api/update_cells: {batch_res}"
        add_col_res = _post("/api/add_column", {"sheet_name": "Alunos", "after_col": 1})
        assert add_col_res.get("success") is True, f"Falha em /api/add_column: {add_col_res}"
        undo_col_res = _post("/api/undo", {})
        assert undo_col_res.get("success") is True, f"Falha em undo de coluna: {undo_col_res}"
        add_res = _post("/api/add_row", {"sheet_name": "Alunos"})
        assert add_res.get("success") is True, f"Falha em /api/add_row: {add_res}"
        del_res = _post(
            "/api/delete_row",
            {
                "sheet_name": "Alunos",
                "mat_idx": int(add_res["highlight_excel_row"]) - 1,
                "page": 1,
                "search_query": "",
            },
        )
        assert del_res.get("success") is True, f"Falha em /api/delete_row: {del_res}"
        undo_res = _post("/api/undo", {})
        assert undo_res.get("success") is True, f"Falha em /api/undo: {undo_res}"
        redo_res = _post("/api/redo", {})
        assert redo_res.get("success") is True, f"Falha em /api/redo: {redo_res}"

        # 4. Executa otimização MILP (testa PuLP + binário cbc.exe empacotado)
        opt_res = _post("/api/run_ensalamento", {"allow_integral": True, "allow_unallocated": True})
        assert opt_res.get("success") is True, f"Falha em /api/run_ensalamento: {opt_res}"
        report["allocated"] = opt_res["summary"]["total_alocados"]
        report["classes_opened"] = opt_res["summary"]["total_salas"]

        # 5. Testa salto para linha e assistente local (resumo + busca por turma)
        jmp_res = _post("/api/jump_row", {"sheet_name": "Alunos", "excel_row": 5})
        assert jmp_res.get("success") is True, f"Falha em /api/jump_row: {jmp_res}"
        ask_res = _post("/api/ask", {"prompt": "Resumo das vagas"})
        assert "Resumo exato" in ask_res.get("answer", ""), f"Falha em /api/ask: {ask_res}"
        ask_cls = _post("/api/ask", {"prompt": "Manhã - A"})
        assert "MANHÃ" in ask_cls.get("answer", "").upper(), f"Falha em busca de turma: {ask_cls}"

        # 6. Testa validador de cabeçalhos (colunas obrigatórias iguais à instancia_2.xlsx)
        bad_hdr_res = _post("/api/update_cell", {"sheet_name": "Alunos", "mat_idx": 0, "col": 0, "value": "ColunaErrada"})
        assert bad_hdr_res.get("success") is True, f"Falha ao alterar cabeçalho: {bad_hdr_res}"
        bad_opt_res = _post("/api/run_ensalamento", {"allow_integral": True, "allow_unallocated": True})
        assert bad_opt_res.get("success") is False and "Nome" in bad_opt_res.get("error", ""), (
            f"Validador de colunas não bloqueou cabeçalho incorreto: {bad_opt_res}"
        )
        fix_hdr_res = _post(
            "/api/resolve_issue",
            {"action": "fix_header", "issue_type": "header", "target_rows": [1], "extra": {"sheet": "Alunos"}},
        )
        assert fix_hdr_res.get("success") is True, f"Falha ao corrigir cabeçalho: {fix_hdr_res}"
        report["column_validator_ok"] = True

        # Reexecuta otimização após restaurar cabeçalho
        opt_res2 = _post("/api/run_ensalamento", {"allow_integral": True, "allow_unallocated": True})
        assert opt_res2.get("success") is True, f"Falha em /api/run_ensalamento pós-fix: {opt_res2}"

        # 7. Testa exportação de PDF limpo p/ alunos (com e sem lista de espera), Relatório do Dashboard e salvamento de Excel
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_pdf = str(Path(tmpdir) / "turmas_teste.pdf")
            pdf_res = backend.export_pdf(tmp_pdf, allow_unallocated=True)
            assert pdf_res.get("success") is True and Path(tmp_pdf).stat().st_size > 1000, f"Falha PDF: {pdf_res}"
            report["pdf_bytes"] = Path(tmp_pdf).stat().st_size

            tmp_dash_pdf = str(Path(tmpdir) / "relatorio_dashboard.pdf")
            dash_pdf_res = backend.export_dashboard_report(tmp_dash_pdf)
            assert dash_pdf_res.get("success") is True and Path(tmp_dash_pdf).stat().st_size > 1000, (
                f"Falha Relatório Dashboard PDF: {dash_pdf_res}"
            )
            report["dashboard_report_pdf_bytes"] = Path(tmp_dash_pdf).stat().st_size

            tmp_xlsx = str(Path(tmpdir) / "planilha_salva.xlsx")
            xlsx_res = backend.save_excel(save_as_path=tmp_xlsx)
            assert xlsx_res.get("success") is True and Path(tmp_xlsx).stat().st_size > 1000, f"Falha XLSX: {xlsx_res}"
            report["xlsx_bytes"] = Path(tmp_xlsx).stat().st_size

        # 8. Testa endpoint interno do Manual de Uso em PDF
        st_man, body_man = _wsgi_call(wsgi_app, "GET", "/manual.pdf")
        assert st_man.startswith("200") and body_man.startswith(b"%PDF") and len(body_man) > 1000, (
            f"Falha em GET /manual.pdf: {st_man}, bytes={len(body_man)}"
        )
        report["manual_pdf_bytes"] = len(body_man)

        # 9. Testa endpoint e persistência de tutorial_status
        tut_post = _post("/api/tutorial_status", {"seen": True})
        assert tut_post.get("seen") is True, f"Falha em POST /api/tutorial_status: {tut_post}"
        tut_get = _post("/api/tutorial_status", {})
        assert tut_get.get("seen") is True, f"Falha ao ler status do tutorial: {tut_get}"
        report["tutorial_status_ok"] = True

        report["ok"] = True

        Path(out_json_path).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return 0
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
        Path(out_json_path).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return 1
    finally:
        if httpd is not None:
            httpd.shutdown()
            httpd.server_close()


def main() -> None:
    if len(sys.argv) >= 3 and sys.argv[1] == "--self-test":
        raise SystemExit(_run_self_test(sys.argv[2]))

    backend = AppBackend()
    window_holder: dict[str, Any] = {}
    wsgi_app = create_wsgi_app(backend, window_holder)
    server_url, httpd = start_local_http_server(wsgi_app)

    icon_file = _find_app_icon()
    icon_arg = str(icon_file) if icon_file else None

    try:
        win = webview.create_window(
            title="Aloca ABC",
            url=server_url,
            width=1340,
            height=820,
            min_size=(980, 600),
        )
        window_holder["win"] = win
        window_holder["force_close"] = False

        def _on_window_closing() -> bool:
            if window_holder.get("force_close") or not backend.dirty:
                return True

            def _prompt_unsaved() -> None:
                try:
                    win.evaluate_js("window.openUnsavedCloseModal && window.openUnsavedCloseModal()")
                except Exception:
                    pass

            threading.Timer(0.01, _prompt_unsaved).start()
            return False

        win.events.closing += _on_window_closing
        webview.start(icon=icon_arg, debug=False)
    finally:
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    main()
