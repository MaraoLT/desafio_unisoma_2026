"""Identidade visual centralizada e componentes reutilizáveis para as imagens do manual Aloca ABC.

Consulte `IDENTIDADE_VISUAL.md` nesta mesma pasta para a especificação completa de cores,
tipografia, espaçamentos e regras de composição.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Raiz do repositório (independente do sistema operacional)
REPO_ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = REPO_ROOT / "docs" / "assets"

# =============================================================================
# Paleta Oficial Aloca ABC (RGB)
# =============================================================================
TEAL = (0, 92, 138)              # #005C8A — Primário / Cabeçalhos / Badge 1
CYAN = (14, 118, 188)            # #0E76BC — Secundário / Pill aba 2
AMBER = (217, 119, 6)            # #D97706 — Atenção / Parâmetros / Badge 2
GREEN = (16, 124, 65)            # #107C41 — Sucesso / Aba ativa / Badge 3 / Check
RED = (220, 38, 38)              # #DC2626 — Erro impeditivo [IMPEDITIVA]

DARK = (15, 23, 42)              # #0F172A — Texto principal
MUTED = (71, 85, 105)            # #475569 — Texto secundário
SUBTLE_TEXT = (148, 163, 184)    # #94A3B8 — Notas discretas

BORDER = (203, 213, 225)         # #CBD5E1 — Borda de cards e prints
LIGHT_BORDER = (226, 232, 240)   # #E2E8F0 — Borda suave interna

BG_CARD = (248, 250, 252)        # #F8FAFC — Fundo dos cards
BG_PANEL_NOTE = (250, 252, 255)  # #FAFCFF — Fundo suave para área de notas
BG_TEAL_SOFT = (240, 249, 255)   # #F0F9FF — Fundo callout informativo
BORDER_TEAL_SOFT = (186, 230, 253)  # #BAE6FD
BG_AMBER_SOFT = (255, 251, 235)  # #FFFBEB — Fundo callout alerta
BORDER_AMBER_SOFT = (253, 230, 138)  # #FDE68A
BG_GREEN_SOFT = (240, 253, 244)  # #F0FDF4 — Fundo callout sucesso
BORDER_GREEN_SOFT = (187, 247, 208)  # #BBF7D0
BG_RED_SOFT = (254, 242, 242)    # #FEF2F2 — Fundo callout erro
BORDER_RED_SOFT = (254, 202, 202)    # #FECACA

WHITE = (255, 255, 255)

# =============================================================================
# Carregamento Multiplataforma de Fontes (Linux / Windows / macOS)
# =============================================================================
_FONT_CANDIDATES_REGULAR = [
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/calibri.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
]

_FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/calibrib.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]


def _resolve_font_path(bold: bool = False) -> str | None:
    candidates = _FONT_CANDIDATES_BOLD if bold else _FONT_CANDIDATES_REGULAR
    for candidate in candidates:
        if Path(candidate).is_file():
            return candidate
    return None


def load_font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Carrega a fonte padrão da identidade visual (Noto Sans / Segoe UI / Arial)."""
    font_path = _resolve_font_path(bold=bold)
    if font_path:
        return ImageFont.truetype(font_path, size)
    return ImageFont.load_default()


# =============================================================================
# Componentes Visuais Reutilizáveis
# =============================================================================
def draw_figure_header(
    draw: ImageDraw.ImageDraw,
    canvas_w: int,
    title: str,
    subtitle: str,
    *,
    pad_x: int = 26,
) -> int:
    """Desenha o cabeçalho padrão da figura e retorna o Y da linha divisória."""
    f_title = load_font(21, bold=True)
    f_subtitle = load_font(13, bold=False)
    draw.text((pad_x, 16), title, fill=TEAL, font=f_title)
    draw.text((pad_x, 45), subtitle, fill=MUTED, font=f_subtitle)
    line_y = 70
    draw.line([(pad_x, line_y), (canvas_w - pad_x, line_y)], fill=TEAL, width=2)
    return line_y


def draw_badge(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    r: int,
    label: str,
    fill: tuple[int, int, int],
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    *,
    outline: tuple[int, int, int] = WHITE,
    outline_w: int = 2,
) -> None:
    """Desenha um badge circular numerado ('1', '2', '3') ou checkmark vetorial ('CHECK')."""
    draw.ellipse(
        [cx - r, cy - r, cx + r, cy + r],
        fill=fill,
        outline=outline,
        width=outline_w,
    )
    if label == "CHECK":
        draw.line([(cx - 4, cy), (cx - 1, cy + 3)], fill=WHITE, width=2)
        draw.line([(cx - 1, cy + 3), (cx + 5, cy - 4)], fill=WHITE, width=2)
    else:
        bbox = draw.textbbox((0, 0), label, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), label, fill=WHITE, font=font)


def draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    fill: tuple[int, int, int],
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    *,
    pad_x: int = 11,
    h: int = 22,
) -> int:
    """Desenha uma pill arredondada centralizada e retorna a coordenada X final."""
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    w = tw + 2 * pad_x
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=fill)
    draw.text((x + pad_x - bbox[0], y + (h - th) / 2 - bbox[1]), text, fill=WHITE, font=font)
    return x + w


def draw_rich_line(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    segments: list[tuple[str, ImageFont.FreeTypeFont | ImageFont.ImageFont, tuple[int, int, int]]],
) -> int:
    """Desenha uma linha composta por múltiplos trechos com fontes e cores distintas."""
    cur_x = x
    for text, font, color in segments:
        draw.text((cur_x, y), text, fill=color, font=font)
        bbox = draw.textbbox((cur_x, y), text, font=font)
        cur_x = bbox[2]
    return cur_x


def draw_highlighted_rect(
    img: Image.Image,
    box: tuple[int, int, int, int],
    color: tuple[int, int, int],
    *,
    width: int = 3,
    tint_alpha: int = 22,
    radius: int = 4,
) -> None:
    """Aplica um destaque retangular semitransparente com borda nítida sobre um canvas RGBA."""
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle(box, radius=radius, fill=(*color, tint_alpha), outline=(*color, 255), width=width)
    img.alpha_composite(overlay)


def draw_callout_banner(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    *,
    badge_label: str,
    segments: list[tuple[str, ImageFont.FreeTypeFont | ImageFont.ImageFont, tuple[int, int, int]]],
    accent: tuple[int, int, int] = TEAL,
    bg: tuple[int, int, int] = BG_TEAL_SOFT,
    border: tuple[int, int, int] = BORDER_TEAL_SOFT,
    h: int = 34,
) -> int:
    """Desenha um banner de callout com barra lateral de destaque e badge numerado."""
    f_badge = load_font(12, bold=True)
    draw.rounded_rectangle([x0, y0, x1, y0 + h], radius=6, fill=bg, outline=border, width=1)
    draw.rectangle([x0, y0 + 1, x0 + 4, y0 + h - 1], fill=accent)
    draw_badge(draw, x0 + 20, y0 + h // 2, 10, badge_label, accent, f_badge, outline=bg, outline_w=1)
    draw_rich_line(draw, x0 + 36, y0 + 9, segments)
    return y0 + h


def draw_arrow_down(
    draw: ImageDraw.ImageDraw,
    x: int,
    y_start: int,
    y_end: int,
    color: tuple[int, int, int],
) -> None:
    """Desenha uma seta vertical apontando para baixo."""
    draw.line([(x, y_start), (x, y_end - 4)], fill=color, width=2)
    draw.polygon([(x, y_end - 1), (x - 5, y_end - 9), (x + 5, y_end - 9)], fill=color)


def draw_arrow_right(
    draw: ImageDraw.ImageDraw,
    x_start: int,
    x_end: int,
    y: int,
    color: tuple[int, int, int],
) -> None:
    """Desenha uma seta horizontal apontando para a direita."""
    draw.line([(x_start, y), (x_end - 3, y)], fill=color, width=2)
    draw.polygon([(x_end, y), (x_end - 6, y - 4), (x_end - 6, y + 4)], fill=color)
