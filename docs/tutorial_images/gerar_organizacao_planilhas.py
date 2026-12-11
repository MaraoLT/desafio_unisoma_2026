"""Gera a imagem didática `docs/assets/organizacao_planilhas.png` (Seção 2 do Manual Aloca ABC).

Combina os prints reais da ferramenta (`docs/assets/aba-alunos.png` e `docs/assets/aba-turmas.png`)
com os destaques e legendas definidos em `docs/tutorial_images/IDENTIDADE_VISUAL.md`.

Execução (a partir da raiz do repositório):
    python docs/tutorial_images/gerar_organizacao_planilhas.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw

# Garante importação direta tanto via `python docs/tutorial_images/gerar_organizacao_planilhas.py`
# quanto via `python -m docs.tutorial_images.gerar_organizacao_planilhas`.
_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from theme import (  # noqa: E402
    AMBER,
    ASSETS_DIR,
    BG_CARD,
    BG_PANEL_NOTE,
    BORDER,
    CYAN,
    DARK,
    GREEN,
    LIGHT_BORDER,
    MUTED,
    SUBTLE_TEXT,
    TEAL,
    WHITE,
    draw_arrow_down,
    draw_arrow_right,
    draw_badge,
    draw_callout_banner,
    draw_figure_header,
    draw_highlighted_rect,
    draw_pill,
    draw_rich_line,
    load_font,
)

ALUNOS_PATH = ASSETS_DIR / "aba-alunos.png"
TURMAS_PATH = ASSETS_DIR / "aba-turmas.png"
OUT_PATH = ASSETS_DIR / "organizacao_planilhas.png"


def build_clean_alunos_crop(src: Image.Image) -> Image.Image:
    """Recorta a grade da aba Alunos (A..C, linhas 1..5 + barra de abas inferior) sem espaço morto."""
    x0, x1 = 4, 609
    w = x1 - x0
    top = src.crop((x0, 45, x1, 214))
    bot = src.crop((x0, 598, x1, 636))

    spacer_h = 26
    total_h = top.height + spacer_h + bot.height
    out = Image.new("RGB", (w, total_h), WHITE)
    out.paste(top, (0, 0))

    d = ImageDraw.Draw(out)
    d.line([(0, top.height), (0, top.height + spacer_h)], fill=LIGHT_BORDER, width=1)
    d.line([(w - 1, 0), (w - 1, total_h - 1)], fill=LIGHT_BORDER, width=1)
    f_dots = load_font(11, bold=False)
    d.text((62, top.height + 6), "...  demais alunos cadastrados nas linhas seguintes", fill=SUBTLE_TEXT, font=f_dots)

    out.paste(bot, (0, top.height + spacer_h))
    d.rectangle([0, 0, w - 1, total_h - 1], outline=BORDER, width=1)
    return out


def build_clean_turmas_crop(src: Image.Image) -> Image.Image:
    """Recorta a grade da aba Turmas (A..B + área limpa à direita para legendas por linha + barra de abas)."""
    x0 = 4
    w = 605
    top_ab = src.crop((x0, 45, x0 + 300, 214))
    bot = src.crop((x0, 598, x0 + w, 636))

    spacer_h = 26
    total_h = top_ab.height + spacer_h + bot.height
    out = Image.new("RGB", (w, total_h), WHITE)
    out.paste(top_ab, (0, 0))

    d = ImageDraw.Draw(out)
    d.line([(299, 0), (299, top_ab.height - 1)], fill=LIGHT_BORDER, width=1)
    d.rectangle([300, 0, w - 1, top_ab.height + spacer_h - 1], fill=BG_PANEL_NOTE)

    f_hdr = load_font(11, bold=True)
    d.text((318, 9), "SIGNIFICADO DE CADA LINHA", fill=MUTED, font=f_hdr)
    d.line([(318, 28), (w - 14, 28)], fill=LIGHT_BORDER, width=1)

    row_notes = [
        (70, "Qtd. de turmas no turno da manhã"),
        (98, "Qtd. de turmas no turno da tarde"),
        (126, "Vagas por turma no turno da manhã"),
        (154, "Vagas por turma no turno da tarde"),
    ]
    f_note = load_font(12, bold=False)
    for cy, note in row_notes:
        draw_arrow_right(d, 304, 322, cy, AMBER)
        d.rounded_rectangle([326, cy - 11, w - 12, cy + 11], radius=5, fill=WHITE, outline=LIGHT_BORDER, width=1)
        bbox = d.textbbox((0, 0), note, font=f_note)
        th = bbox[3] - bbox[1]
        d.text((334, cy - th / 2 - bbox[1]), note, fill=DARK, font=f_note)

    f_sub = load_font(11, bold=False)
    d.text((14, top_ab.height + 6), "Apenas estas 4 linhas são necessárias nesta aba", fill=SUBTLE_TEXT, font=f_sub)

    out.paste(bot, (0, top_ab.height + spacer_h))
    d.rectangle([0, 0, w - 1, total_h - 1], outline=BORDER, width=1)
    return out


def generate() -> Path:
    im_alunos_raw = Image.open(ALUNOS_PATH).convert("RGB")
    im_turmas_raw = Image.open(TURMAS_PATH).convert("RGB")

    crop_alunos = build_clean_alunos_crop(im_alunos_raw)
    crop_turmas = build_clean_turmas_crop(im_turmas_raw)

    pad_x = 26
    gap_cards = 22
    card_pad = 20
    card_w = crop_alunos.width + 2 * card_pad  # 645 px
    canvas_w = 2 * pad_x + 2 * card_w + gap_cards  # 1364 px
    canvas_h = 562

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (*WHITE, 255))
    draw = ImageDraw.Draw(canvas)

    f_card_title = load_font(15, bold=True)
    f_pill = load_font(11, bold=True)
    f_badge = load_font(12, bold=True)
    f_key_b = load_font(12, bold=True)
    f_key_r = load_font(12, bold=False)

    # Cabeçalho superior da figura
    draw_figure_header(
        draw,
        canvas_w,
        "Organização Obrigatória das Planilhas — Abas Alunos e Turmas",
        "Mantenha os cabeçalhos exatos na Linha 1 de cada aba e as 4 linhas obrigatórias de parâmetros na coluna Recursos.",
        pad_x=pad_x,
    )

    card_y = 84
    card_h = canvas_h - card_y - 18

    # =========================================================================
    # CARD ESQUERDO: ABA ALUNOS
    # =========================================================================
    c1_x = pad_x
    draw.rounded_rectangle(
        [c1_x, card_y, c1_x + card_w, card_y + card_h],
        radius=10,
        fill=BG_CARD,
        outline=BORDER,
        width=1,
    )

    pill1_end = draw_pill(draw, c1_x + card_pad, card_y + 14, "ABA: ALUNOS", TEAL, f_pill)
    draw.text((pill1_end + 12, card_y + 15), "Colunas obrigatórias na Linha 1", fill=DARK, font=f_card_title)

    b1_y = card_y + 46
    b1_bottom = draw_callout_banner(
        draw,
        c1_x + card_pad,
        b1_y,
        c1_x + card_w - card_pad,
        badge_label="1",
        segments=[
            ("Cabeçalhos obrigatórios (Linha 1): ", f_key_b, TEAL),
            ("Nome", f_key_b, DARK),
            (", ", f_key_r, DARK),
            ("Sexo", f_key_b, DARK),
            (" e ", f_key_r, DARK),
            ("Disponibilidade", f_key_b, DARK),
        ],
    )

    img1_x = c1_x + card_pad
    img1_y = b1_y + 48
    canvas.paste(crop_alunos, (img1_x, img1_y))

    # Destaque (1): Linha 1 da Aba Alunos (A1:C1) + aba inferior ativa
    r1_box = (img1_x + 49, img1_y + 27, img1_x + 603, img1_y + 57)
    draw_highlighted_rect(canvas, r1_box, TEAL, width=3, tint_alpha=20)
    tab1_box = (img1_x + 8, img1_y + 197, img1_x + 83, img1_y + 230)
    draw_highlighted_rect(canvas, tab1_box, GREEN, width=2, tint_alpha=12)

    draw = ImageDraw.Draw(canvas)
    draw_arrow_down(draw, img1_x + 125, b1_bottom, r1_box[1], TEAL)
    draw_badge(draw, r1_box[2] - 14, (r1_box[1] + r1_box[3]) // 2, 10, "1", TEAL, f_badge)

    leg1_y = img1_y + crop_alunos.height + 16
    draw.rounded_rectangle(
        [c1_x + card_pad, leg1_y, c1_x + card_w - card_pad, card_y + card_h - 14],
        radius=7,
        fill=WHITE,
        outline=LIGHT_BORDER,
        width=1,
    )
    draw_badge(draw, c1_x + card_pad + 18, leg1_y + 21, 10, "1", TEAL, f_badge, outline=WHITE)
    draw_rich_line(
        draw,
        c1_x + card_pad + 34,
        leg1_y + 13,
        [
            ("Linha 1 obrigatória: ", f_key_b, TEAL),
            ("mantenha os títulos exatos sem erros de digitação.", f_key_r, DARK),
        ],
    )
    draw_badge(draw, c1_x + card_pad + 18, leg1_y + 50, 10, "CHECK", GREEN, f_badge, outline=WHITE)
    draw_rich_line(
        draw,
        c1_x + card_pad + 34,
        leg1_y + 42,
        [
            ("Linhas seguintes: ", f_key_b, GREEN),
            ("preencha os dados dos estudantes (1 aluno por linha).", f_key_r, DARK),
        ],
    )
    draw_rich_line(
        draw,
        c1_x + card_pad + 34,
        leg1_y + 72,
        [
            ("Dica: ", f_key_b, MUTED),
            ("se algum cabeçalho estiver errado, um card de alerta indica o ajuste.", f_key_r, MUTED),
        ],
    )

    # =========================================================================
    # CARD DIREITO: ABA TURMAS
    # =========================================================================
    c2_x = c1_x + card_w + gap_cards
    draw.rounded_rectangle(
        [c2_x, card_y, c2_x + card_w, card_y + card_h],
        radius=10,
        fill=BG_CARD,
        outline=BORDER,
        width=1,
    )

    pill2_end = draw_pill(draw, c2_x + card_pad, card_y + 14, "ABA: TURMAS", CYAN, f_pill)
    draw.text((pill2_end + 12, card_y + 15), "Cabeçalhos e 4 linhas obrigatórias", fill=DARK, font=f_card_title)

    b2_y = card_y + 46
    b2_bottom = draw_callout_banner(
        draw,
        c2_x + card_pad,
        b2_y,
        c2_x + card_w - card_pad,
        badge_label="1",
        segments=[
            ("Cabeçalhos obrigatórios (Linha 1): ", f_key_b, TEAL),
            ("Recursos", f_key_b, DARK),
            (" e ", f_key_r, DARK),
            ("Quantidade", f_key_b, DARK),
        ],
    )

    img2_x = c2_x + card_pad
    img2_y = b2_y + 48
    canvas.paste(crop_turmas, (img2_x, img2_y))

    # Destaques (1) Linha 1, (2) Coluna Recursos, (3) Coluna Quantidade + aba ativa
    t1_box = (img2_x + 49, img2_y + 27, img2_x + 299, img2_y + 57)
    t2_box = (img2_x + 49, img2_y + 57, img2_x + 182, img2_y + 169)
    t3_box = (img2_x + 183, img2_y + 57, img2_x + 299, img2_y + 169)
    tab2_box = (img2_x + 85, img2_y + 197, img2_x + 158, img2_y + 230)

    draw_highlighted_rect(canvas, t1_box, TEAL, width=3, tint_alpha=20)
    draw_highlighted_rect(canvas, t2_box, AMBER, width=3, tint_alpha=24)
    draw_highlighted_rect(canvas, t3_box, GREEN, width=3, tint_alpha=22)
    draw_highlighted_rect(canvas, tab2_box, GREEN, width=2, tint_alpha=12)

    draw = ImageDraw.Draw(canvas)
    draw_arrow_down(draw, img2_x + 76, b2_bottom, t1_box[1], TEAL)
    draw_badge(draw, t1_box[2] - 14, (t1_box[1] + t1_box[3]) // 2, 10, "1", TEAL, f_badge)
    draw_badge(draw, t2_box[2] - 14, t2_box[3] - 14, 10, "2", AMBER, f_badge)
    draw_badge(draw, t3_box[2] - 14, t3_box[3] - 14, 10, "3", GREEN, f_badge)

    leg2_y = img2_y + crop_turmas.height + 16
    draw.rounded_rectangle(
        [c2_x + card_pad, leg2_y, c2_x + card_w - card_pad, card_y + card_h - 14],
        radius=7,
        fill=WHITE,
        outline=LIGHT_BORDER,
        width=1,
    )
    draw_badge(draw, c2_x + card_pad + 18, leg2_y + 21, 10, "1", TEAL, f_badge, outline=WHITE)
    draw_rich_line(
        draw,
        c2_x + card_pad + 34,
        leg2_y + 13,
        [
            ("Linha 1 obrigatória: ", f_key_b, TEAL),
            ("cabeçalhos ", f_key_r, DARK),
            ("Recursos", f_key_b, DARK),
            (" e ", f_key_r, DARK),
            ("Quantidade", f_key_b, DARK),
            (".", f_key_r, DARK),
        ],
    )
    draw_badge(draw, c2_x + card_pad + 18, leg2_y + 50, 10, "2", AMBER, f_badge, outline=WHITE)
    draw_rich_line(
        draw,
        c2_x + card_pad + 34,
        leg2_y + 42,
        [
            ("Coluna Recursos (linhas 2–5): ", f_key_b, AMBER),
            ("manter exatamente os 4 nomes acima.", f_key_r, DARK),
        ],
    )
    draw_badge(draw, c2_x + card_pad + 18, leg2_y + 79, 10, "3", GREEN, f_badge, outline=WHITE)
    draw_rich_line(
        draw,
        c2_x + card_pad + 34,
        leg2_y + 71,
        [
            ("Coluna Quantidade (linhas 2–5): ", f_key_b, GREEN),
            ("preencher apenas números inteiros.", f_key_r, DARK),
        ],
    )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(OUT_PATH, format="PNG", optimize=True)
    return OUT_PATH


if __name__ == "__main__":
    out = generate()
    print(f"Imagem gerada com sucesso: {out}")
