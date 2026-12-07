#!/usr/bin/env python3
import sys
import json
import os
from PIL import Image, ImageDraw, ImageFont

def find_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    try:
        return ImageFont.load_default()
    except Exception:
        return None

def get_fonts(scale=2):
    serif_candidates = [
        "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ]
    sans_candidates = [
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    sans_bold_candidates = [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    
    fonts = {
        'masthead': find_font(serif_candidates, int(52 * scale)),
        'date': find_font(sans_bold_candidates, int(24 * scale)),
        'edition': find_font(sans_candidates, int(13 * scale)),
        'chip': find_font(sans_bold_candidates, int(12 * scale)),
        'source': find_font(sans_candidates, int(11 * scale)),
        'lead_headline': find_font(serif_candidates, int(38 * scale)),
        'lead_summary': find_font(sans_candidates, int(20 * scale)),
        'stat_big': find_font(serif_candidates, int(38 * scale)),
        'stat_caption': find_font(sans_candidates, int(13 * scale)),
        'chart_title': find_font(sans_bold_candidates, int(12 * scale)),
        'chart_label': find_font(sans_candidates, int(13 * scale)),
        'chart_value': find_font(sans_bold_candidates, int(13 * scale)),
        'footnote': find_font(sans_candidates, int(12 * scale)),
        'grid_headline': find_font(serif_candidates, int(24 * scale)),
        'grid_summary': find_font(sans_candidates, int(18 * scale)),
        'market_label': find_font(sans_bold_candidates, int(13 * scale)),
        'market_sub': find_font(sans_candidates, int(11 * scale)),
        'market_item_name': find_font(sans_bold_candidates, int(11 * scale)),
        'market_item_val': find_font(sans_bold_candidates, int(18 * scale)),
        'also_today': find_font(sans_candidates, int(10 * scale)),
        'footer': find_font(sans_candidates, int(13 * scale)),
    }
    return fonts

def wrap_text(text, font, max_width, draw):
    words = text.split()
    if not words:
        return [""]
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        w = bbox[2] - bbox[0]
        if w <= max_width or not current_line:
            current_line.append(word)
        else:
            lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def fit_text(text, font_candidates, max_width, max_lines, draw, min_size=14):
    start_size = getattr(font_candidates, 'size', 32)
    for size in range(start_size, min_size - 1, -2):
        font = font_candidates
        if hasattr(font, 'path'):
            try:
                f = ImageFont.truetype(font.path, size)
            except Exception:
                f = font
        else:
            f = font
        lines = wrap_text(text, f, max_width, draw)
        if len(lines) <= max_lines:
            return lines, f
    f = font_candidates
    if hasattr(f, 'path'):
        try:
            f = ImageFont.truetype(f.path, min_size)
        except Exception:
            pass
    return wrap_text(text, f, max_width, draw)[:max_lines], f

def draw_globe(draw, x, y, r, ink_color, red_color):
    draw.ellipse([x - r, y - r, x + r, y + r], outline=ink_color, width=max(2, r // 15))
    draw.arc([x - r, y - r // 2, x + r, y + r // 2], 0, 360, fill=ink_color, width=max(1, r // 25))
    draw.arc([x - r // 2, y - r, x + r // 2, y + r], 0, 360, fill=ink_color, width=max(1, r // 25))
    dr = r // 5
    draw.ellipse([x - dr // 2 + r // 3, y - dr // 2 - r // 4, x + dr // 2 + r // 3, y + dr // 2 - r // 4], fill=red_color)

def draw_triangle(draw, x, y, size, up=True, color=(31, 78, 121)):
    if up:
        points = [(x, y - size), (x - size, y + size), (x + size, y + size)]
    else:
        points = [(x, y + size), (x - size, y - size), (x + size, y - size)]
    draw.polygon(points, fill=color)

def render_poster(json_path, output_path):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    scale = 2
    W, H = 1024 * scale, 1024 * scale
    im = Image.new("RGB", (W, H), color="#FAF6EE")
    draw = ImageDraw.Draw(im)

    fonts = get_fonts(scale)

    paper = "#FAF6EE"
    ink = "#16130E"
    red = "#B3231B"
    grey = "#666055"
    light_panel = "#F0EBE1"
    border_grey = "#D8D0C5"
    blue = "#1F4E79"
    green = "#2A7B4C"
    red_orange = "#C0392B"

    margin = 40 * scale
    content_w = W - 2 * margin

    # ==================== BOTTOM-UP LAYOUT RESERVATIONS ====================
    footer_h = 24 * scale
    footer_gap = 14 * scale
    markets_h = 74 * scale
    also_today_h = 22 * scale
    also_today_gap = 10 * scale
    markets_gap = 14 * scale
    grid_gap = 10 * scale

    # Total bottom reserved height
    bottom_reserved = footer_h + footer_gap + markets_h + also_today_h + also_today_gap + markets_gap + grid_gap
    canvas_bottom_limit = H - margin - footer_h - footer_gap

    # 1. Masthead
    y = 24 * scale
    draw.line([margin, y, W - margin, y], fill=ink, width=3 * scale)
    draw.line([margin, y + 5 * scale, W - margin, y + 5 * scale], fill=ink, width=1 * scale)
    y += 14 * scale

    draw_globe(draw, margin + 28 * scale, y + 26 * scale, 24 * scale, ink, red)

    title_text = "THE WORLD IN A DAY"
    t_bbox = draw.textbbox((0, 0), title_text, font=fonts['masthead'])
    tw = t_bbox[2] - t_bbox[0]
    draw.text(((W - tw) // 2, y + 2 * scale), title_text, fill=ink, font=fonts['masthead'])
    y += 56 * scale

    date_text = data.get("date_display", "SATURDAY, 5 DECEMBER 2026")
    d_bbox = draw.textbbox((0, 0), date_text, font=fonts['date'])
    dw = d_bbox[2] - d_bbox[0]
    dx = (W - dw) // 2
    draw.text((dx, y), date_text, fill=ink, font=fonts['date'])
    
    rule_w = 60 * scale
    rule_y = y + 12 * scale
    draw.line([dx - rule_w - 16 * scale, rule_y, dx - 16 * scale, rule_y], fill=red, width=2 * scale)
    draw.line([dx + dw + 16 * scale, rule_y, dx + dw + rule_w + 16 * scale, rule_y], fill=red, width=2 * scale)
    y += 36 * scale

    ed_text = data.get("edition_line", "GLOBAL BROADSHEET EDITION · NO. 339")
    e_bbox = draw.textbbox((0, 0), ed_text, font=fonts['edition'])
    ew = e_bbox[2] - e_bbox[0]
    draw.text(((W - ew) // 2, y), ed_text, fill=grey, font=fonts['edition'])
    y += 24 * scale

    draw.line([margin, y, W - margin, y], fill=border_grey, width=2 * scale)
    y += 16 * scale

    top_content_y = y

    # ==================== LEAD & STAT PANEL ZONE ====================
    lead_col_w = 620 * scale
    stat_col_w = content_w - lead_col_w - 20 * scale
    stat_col_x = margin + lead_col_w + 20 * scale

    # Lead Story Content
    lead = data.get("lead", {})
    l_cat = lead.get("category", "MARKETS").upper()
    l_reg = lead.get("region", "").upper()
    l_label = f"{l_cat} · {l_reg}" if l_reg else l_cat
    l_source = lead.get("source", "")
    l_headline = lead.get("headline", "")
    l_summary = lead.get("summary", "")

    # Chip row check
    src_bbox = draw.textbbox((0, 0), l_source, font=fonts['source'])
    src_w = src_bbox[2] - src_bbox[0]
    chip_bbox = draw.textbbox((0, 0), l_label, font=fonts['chip'])
    chip_w = chip_bbox[2] - chip_bbox[0]
    
    if chip_w + src_w + 30 * scale > lead_col_w:
        if " · " in l_source:
            l_source = l_source.split(" · ")[0]
        src_bbox = draw.textbbox((0, 0), l_source, font=fonts['source'])
        src_w = src_bbox[2] - src_bbox[0]
    if chip_w + src_w + 30 * scale > lead_col_w:
        l_label = l_cat

    # Draw Lead Chip Row
    lead_start_y = y
    draw.rectangle([margin, y + 2 * scale, margin + 12 * scale, y + 14 * scale], fill=red)
    draw.text((margin + 20 * scale, y), l_label, fill=red, font=fonts['chip'])
    draw.text((margin + lead_col_w - src_w, y), l_source, fill=grey, font=fonts['source'])
    y += 26 * scale

    # Lead Headline (max 2 lines)
    hl_lines, hl_font = fit_text(l_headline, fonts['lead_headline'], lead_col_w, 2, draw, min_size=26 * scale)
    for line in hl_lines:
        draw.text((margin, y), line, fill=ink, font=hl_font)
        y += hl_font.size * 1.15
    y += 6 * scale

    # Lead Summary (max 3 lines)
    sum_lines, sum_font = fit_text(l_summary, fonts['lead_summary'], lead_col_w, 3, draw, min_size=17 * scale)
    for line in sum_lines:
        draw.text((margin, y), line, fill=ink, font=sum_font)
        y += sum_font.size * 1.2
    
    lead_text_bottom = y

    # Stat Panel Content & Height
    stat = lead.get("stat", {})
    big_num = stat.get("big", "")
    caption = stat.get("caption", "")
    footnote = stat.get("footnote", "")
    chart = lead.get("chart", {})
    chart_title = chart.get("title", "")
    bars = chart.get("bars", [])

    sp_y = top_content_y
    sp_content_start = sp_y + 14 * scale
    
    # Big num height
    b_bbox = draw.textbbox((0, 0), big_num, font=fonts['stat_big'])
    bw = b_bbox[2] - b_bbox[0]
    sp_content_start += 42 * scale

    # Caption height
    c_lines, c_font = fit_text(caption, fonts['stat_caption'], stat_col_w - 24 * scale, 1, draw, min_size=11 * scale)
    sp_content_start += 24 * scale

    # Chart title & bars height
    sp_content_start += 20 * scale # title
    bar_row_h = 24 * scale
    sp_content_start += len(bars[:3]) * bar_row_h

    # Footnote height if present
    if footnote:
        sp_content_start += 22 * scale

    sp_content_start += 16 * scale # bottom padding
    stat_panel_h = sp_content_start - top_content_y

    # Draw Stat Panel background
    draw.rounded_rectangle([stat_col_x, top_content_y, stat_col_x + stat_col_w, top_content_y + stat_panel_h], radius=10 * scale, fill=light_panel, outline=border_grey, width=2 * scale)

    # Render Stat Panel contents
    sp_render_y = top_content_y + 12 * scale
    draw.text((stat_col_x + (stat_col_w - bw) // 2, sp_render_y), big_num, fill=red, font=fonts['stat_big'])
    sp_render_y += 44 * scale

    for line in c_lines:
        c_bbox = draw.textbbox((0, 0), line, font=c_font)
        cw = c_bbox[2] - c_bbox[0]
        draw.text((stat_col_x + (stat_col_w - cw) // 2, sp_render_y), line, fill=ink, font=c_font)
    sp_render_y += 24 * scale

    draw.text((stat_col_x + 12 * scale, sp_render_y), chart_title, fill=grey, font=fonts['chart_title'])
    sp_render_y += 22 * scale

    # Chart bars with right-aligned value labels (never overlapping bars)
    # Reserve right space for values (e.g. 55px width)
    val_space = 52 * scale
    bar_w_max = stat_col_w - 24 * scale - 85 * scale - val_space
    
    for i, bar in enumerate(bars[:3]):
        b_label = str(bar[0])
        b_val = float(bar[1])
        draw.text((stat_col_x + 12 * scale, sp_render_y + 1 * scale), b_label, fill=ink, font=fonts['chart_label'])
        
        max_v = max([float(x[1]) for x in bars[:3]] or [100.0])
        if max_v <= 0: max_v = 1.0
        bw_curr = int((b_val / max_v) * bar_w_max)
        if bw_curr < 8 * scale: bw_curr = 8 * scale
        
        b_color = blue if i == 0 else red
        bar_start_x = stat_col_x + 85 * scale
        draw.rounded_rectangle([bar_start_x, sp_render_y + 4 * scale, bar_start_x + bw_curr, sp_render_y + 15 * scale], radius=3 * scale, fill=b_color)
        
        # Value drawn to the right of the bar
        val_str = f"{b_val:.1f}"
        draw.text((bar_start_x + bar_w_max + 8 * scale, sp_render_y), val_str, fill=ink, font=fonts['chart_value'])
        sp_render_y += bar_row_h

    if footnote:
        fn_lines, fn_font = fit_text(footnote, fonts['footnote'], stat_col_w - 24 * scale, 1, draw, min_size=10 * scale)
        for line in fn_lines:
            draw.text((stat_col_x + 12 * scale, sp_render_y + 2 * scale), line, fill=grey, font=fn_font)

    # Lead zone bottom line is max of text bottom and panel bottom
    lead_zone_bottom = max(lead_text_bottom, top_content_y + stat_panel_h) + 12 * scale
    draw.line([margin, lead_zone_bottom, W - margin, lead_zone_bottom], fill=border_grey, width=2 * scale)

    # ==================== BOTTOM-UP GRID & STRIP CALCULATION ====================
    # Markets strip top Y
    markets_y = H - margin - footer_h - footer_gap - markets_h
    also_today_y = markets_y - also_today_gap - also_today_h

    # Story grid top Y
    grid_top_y = lead_zone_bottom + 12 * scale
    # Available height for 3 grid rows
    available_grid_h = also_today_y - grid_top_y - markets_gap
    row_h = available_grid_h / 3.0

    # ==================== STORY GRID (2x3) ====================
    stories = data.get("stories", [])
    grid_cols = 2
    grid_rows = 3
    col_gap = 24 * scale
    card_w = (content_w - col_gap) * 0.5

    for idx, story in enumerate(stories[:6]):
        r = idx // grid_cols
        c = idx % grid_cols
        cx = margin + c * (card_w + col_gap)
        cy = int(grid_top_y + r * row_h)

        s_cat = story.get("category", "").upper()
        s_reg = story.get("region", "").upper()
        s_label = f"{s_cat} · {s_reg}" if s_reg else s_cat
        s_source = story.get("source", "")
        s_hl = story.get("headline", "")
        s_sum = story.get("summary", "")

        s_chip_bbox = draw.textbbox((0, 0), s_label, font=fonts['chip'])
        s_chip_w = s_chip_bbox[2] - s_chip_bbox[0]
        s_src_bbox = draw.textbbox((0, 0), s_source, font=fonts['source'])
        s_src_w = s_src_bbox[2] - s_src_bbox[0]

        if s_chip_w + s_src_w + 24 * scale > card_w:
            if " · " in s_source:
                s_source = s_source.split(" · ")[0]
            s_src_bbox = draw.textbbox((0, 0), s_source, font=fonts['source'])
            s_src_w = s_src_bbox[2] - s_src_bbox[0]
        if s_chip_w + s_src_w + 24 * scale > card_w:
            s_label = s_cat

        # Chip row
        draw.rectangle([cx, cy + 2 * scale, cx + 10 * scale, cy + 12 * scale], fill=red)
        draw.text((cx + 16 * scale, cy), s_label, fill=red, font=fonts['chip'])
        draw.text((cx + card_w - s_src_w, cy), s_source, fill=grey, font=fonts['source'])
        
        card_cy = cy + 22 * scale
        # Headline (max 2 lines)
        gh_lines, gh_font = fit_text(s_hl, fonts['grid_headline'], card_w, 2, draw, min_size=18 * scale)
        for line in gh_lines:
            draw.text((cx, card_cy), line, fill=ink, font=gh_font)
            card_cy += gh_font.size * 1.15
        
        card_cy += 3 * scale
        # Summary (fit remaining row height with bottom pad)
        rem_h = cy + row_h - card_cy - 10 * scale
        max_lines_sum = max(1, int(rem_h / (fonts['grid_summary'].size * 1.15)))
        gs_lines, gs_font = fit_text(s_sum, fonts['grid_summary'], card_w, max_lines_sum, draw, min_size=15 * scale)
        for line in gs_lines:
            draw.text((cx, card_cy), line, fill=ink, font=gs_font)
            card_cy += gs_font.size * 1.15

        # Vertical column separator
        if c == 0:
            sep_x = margin + card_w + col_gap // 2
            draw.line([sep_x, cy, sep_x, cy + row_h - 10 * scale], fill=border_grey, width=1 * scale)

        # Horizontal row separator
        if r < grid_rows - 1 and c == 1:
            h_sep_y = int(cy + row_h - 6 * scale)
            draw.line([margin, h_sep_y, W - margin, h_sep_y], fill=border_grey, width=1 * scale)

    # Hairline above ALSO TODAY strip
    draw.line([margin, also_today_y - 6 * scale, W - margin, also_today_y - 6 * scale], fill=border_grey, width=2 * scale)

    # Draw ALSO TODAY strip
    also_today_text = "ALSO TODAY: US payrolls fell 6,000 in November, jobless rate 4.0% (BLS) · WEF board offers its chair to ECB president Christine Lagarde · Blast at Russia's Sarov nuclear centre kills 5"
    draw.text((margin, also_today_y), also_today_text, fill=ink, font=fonts['also_today'])

    # Hairline above markets strip
    draw.line([margin, markets_y - 8 * scale, W - margin, markets_y - 8 * scale], fill=border_grey, width=2 * scale)

    # ==================== MARKETS STRIP ====================
    markets = data.get("markets", {})
    m_label = markets.get("label", "MARKETS — FRI CLOSE · BTC SAT")
    m_items = markets.get("items", [])

    draw.rounded_rectangle([margin, markets_y, W - margin, markets_y + markets_h], radius=8 * scale, fill=ink)

    parts = m_label.split(" — ")
    part1 = parts[0]
    part2 = parts[1] if len(parts) > 1 else ""

    draw.text((margin + 18 * scale, markets_y + 16 * scale), part1, fill="#FAF6EE", font=fonts['market_label'])
    if part2:
        draw.text((margin + 18 * scale, markets_y + 38 * scale), part2, fill="#A0988C", font=fonts['market_sub'])

    cell_w = (content_w - 240 * scale) / 6
    cell_x_start = margin + 230 * scale
    green = "#3FB96B"

    for i, item in enumerate(m_items[:6]):
        name = item.get("name", "").upper()
        val = item.get("value", "")
        chg = item.get("change", "")
        is_up = not chg.startswith("-") and not chg.startswith("▼")

        cx = cell_x_start + i * cell_w
        cy_item = markets_y + 12 * scale

        draw.text((cx, cy_item), name, fill="#A0988C", font=fonts['market_item_name'])
        
        tri_color = green if is_up else red_orange
        draw_triangle(draw, cx + 10 * scale, cy_item + 27 * scale, 5 * scale, up=is_up, color=tri_color)
        draw.text((cx + 20 * scale, cy_item + 19 * scale), chg, fill=tri_color, font=fonts['market_item_name'])

        draw.text((cx, cy_item + 38 * scale), val, fill="#FAF6EE", font=fonts['market_item_val'])

    # ==================== FOOTER ====================
    footer_y = H - margin - footer_h
    footer_sources = data.get("footer_sources", "")
    compiled = data.get("compiled", "")
    footer_text = f"{footer_sources} · {compiled}" if compiled else footer_sources
    
    f_lines, f_font = fit_text(footer_text, fonts['footer'], content_w, 1, draw, min_size=10 * scale)
    for line in f_lines:
        f_bbox = draw.textbbox((0, 0), line, font=f_font)
        fw = f_bbox[2] - f_bbox[0]
        draw.text(((W - fw) // 2, footer_y), line, fill=grey, font=f_font)

    # Downscale and quantize
    im_down = im.resize((1024, 1024), Image.Resampling.LANCZOS)
    im_quant = im_down.quantize(colors=256, method=Image.Quantize.MEDIANCUT).convert("RGB")
    im_quant.save(output_path, "PNG", optimize=True)

    size_bytes = os.path.getsize(output_path)
    print(f"Rendered poster size: {size_bytes} bytes")
    if size_bytes > 1048576:
        print(f"WARNING: Image size {size_bytes} bytes exceeds 1 MiB limit!", file=sys.stderr)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 poster.py stories.json entry.png")
        sys.exit(1)
    render_poster(sys.argv[1], sys.argv[2])
