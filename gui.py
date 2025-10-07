import gradio as gr
import S_DES
import utils

# ---------------------- Helpers ----------------------

def validate_binary8(bits: str) -> str | None:
    if not isinstance(bits, str):
        return "输入必须是字符串"
    if len(bits) != 8:
        return "必须是8位二进制字符串"
    if set(bits) - {"0", "1"}:
        return "仅允许包含0或1"
    return None


def validate_key10(key: str) -> str | None:
    if not isinstance(key, str):
        return "密钥必须是字符串"
    if len(key) != 10:
        return "密钥必须是10位二进制字符串"
    if set(key) - {"0", "1"}:
        return "密钥仅允许包含0或1"
    return None


# ---------------------- Binary Mode ----------------------

def do_encrypt_binary(plaintext: str, key: str):
    err_p = validate_binary8(plaintext)
    err_k = validate_key10(key)
    if err_p or err_k:
        return "", f"错误：{err_p or ''} {err_k or ''}".strip()
    try:
        return S_DES.encrypt(plaintext, key), "OK"
    except Exception as e:
        return "", f"运行错误：{e}"


def do_decrypt_binary(ciphertext: str, key: str):
    err_c = validate_binary8(ciphertext)
    err_k = validate_key10(key)
    if err_c or err_k:
        return "", f"错误：{err_c or ''} {err_k or ''}".strip()
    try:
        return S_DES.decrypt(ciphertext, key), "OK"
    except Exception as e:
        return "", f"运行错误：{e}"


# ---------------------- ASCII Mode ----------------------

def do_encrypt_ascii(text: str, key: str):
    err_k = validate_key10(key)
    if err_k:
        return "", "", f"错误：{err_k}"
    try:
        raw = S_DES.encrypt_ascii(text, key)
        hex_str = raw.encode("latin1").hex()
        return raw, hex_str, "OK"
    except Exception as e:
        return "", "", f"运行错误：{e}"


def do_decrypt_ascii(text: str, key: str, input_is_hex: bool):
    err_k = validate_key10(key)
    if err_k:
        return "", "", f"错误：{err_k}"
    try:
        if input_is_hex:
            # 从十六进制恢复到原密文字节，再按 latin1 映射到字符串
            bytes_data = bytes.fromhex(text)
            text = bytes_data.decode("latin1")
        raw = S_DES.decrypt_ascii(text, key)
        hex_str = raw.encode("latin1").hex()
        return raw, hex_str, "OK"
    except Exception as e:
        return "", "", f"运行错误：{e}"


# ---------------------- UI ----------------------

def build_flow_steps_encrypt(plaintext: str, key: str):
    err_p = validate_binary8(plaintext)
    err_k = validate_key10(key)
    if err_p or err_k:
        return None, f"错误：{err_p or ''} {err_k or ''}".strip()
    try:
        k1, k2 = S_DES.key_expansion(key)
        s0 = utils.IP(plaintext)
        s1 = S_DES.f_k(k1, s0)
        s2 = s1[4:] + s1[0:4]
        s3 = S_DES.f_k(k2, s2)
        s4 = utils.IP_inverse(s3)
        steps = [
            ("IP", s0),
            ("f_k(K1)", s1),
            ("SWAP", s2),
            ("f_k(K2)", s3),
            ("IP^-1", s4),
        ]
        return steps, "OK"
    except Exception as e:
        return None, f"运行错误：{e}"


def build_flow_steps_decrypt(ciphertext: str, key: str):
    err_c = validate_binary8(ciphertext)
    err_k = validate_key10(key)
    if err_c or err_k:
        return None, f"错误：{err_c or ''} {err_k or ''}".strip()
    try:
        k1, k2 = S_DES.key_expansion(key)
        s0 = utils.IP(ciphertext)
        s1 = S_DES.f_k(k2, s0)
        s2 = s1[4:] + s1[0:4]
        s3 = S_DES.f_k(k1, s2)
        s4 = utils.IP_inverse(s3)
        steps = [
            ("IP", s0),
            ("f_k(K2)", s1),
            ("SWAP", s2),
            ("f_k(K1)", s3),
            ("IP^-1", s4),
        ]
        return steps, "OK"
    except Exception as e:
        return None, f"运行错误：{e}"


def render_flow_svg(steps: list[tuple[str, str]]) -> str:
    if not steps:
        return "<div style='color:#ef4444'>无步骤可显示</div>"
    # 现代化 SVG 流程图（统一样式 + 轻动画）
    node_w, node_h = 170, 84
    gap, margin = 70, 28
    width = margin * 2 + len(steps) * node_w + (len(steps) - 1) * gap
    height = node_h + margin * 2
    svg_parts = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}' viewBox='0 0 {width} {height}' style='background:transparent'>"]
    svg_parts.append("""
    <defs>
      <linearGradient id='nodeGrad' x1='0' y1='0' x2='1' y2='1'>
        <stop offset='0%' stop-color='#4f46e5'/>
        <stop offset='100%' stop-color='#ec4899'/>
      </linearGradient>
      <filter id='shadow' x='-20%' y='-20%' width='140%' height='140%'>
        <feDropShadow dx='0' dy='4' stdDeviation='4' flood-color='#0ea5e9' flood-opacity='0.35'/>
      </filter>
      <marker id='arrowHead' markerWidth='10' markerHeight='10' refX='8' refY='5' orient='auto'>
        <path d='M0,0 L10,5 L0,10 Z' fill='#60a5fa'/>
      </marker>
      <style>
        .title { fill:#e5e7eb; font-size:15px; font-weight:600; text-anchor:middle; font-family:Inter, system-ui, -apple-system, Segoe UI, Roboto; }
        .bits { fill:#ffffff; font-size:18px; font-weight:600; text-anchor:middle; font-family:'JetBrains Mono','Fira Code',Consolas,monospace; }
        .edge { stroke:#60a5fa; stroke-width:2.6; stroke-linecap:round; stroke-dasharray:120 120; }
      </style>
    </defs>
    """)
    x, y = margin, margin
    for i, (name, val) in enumerate(steps):
        svg_parts.append(f"<rect x='{x}' y='{y}' rx='14' ry='14' width='{node_w}' height='{node_h}' fill='url(#nodeGrad)' stroke='#1f2937' stroke-width='2.2' filter='url(#shadow)'/>")
        svg_parts.append(f"<text x='{x + node_w/2}' y='{y + 28}' class='title'>{name}</text>")
        svg_parts.append(f"<text x='{x + node_w/2}' y='{y + 56}' class='bits'>{val}</text>")
        if i < len(steps) - 1:
            ax1 = x + node_w
            ax2 = x + node_w + gap
            ay = y + node_h / 2
            svg_parts.append(f"<path d='M {ax1} {ay} H {ax2 - 12}' class='edge' marker-end='url(#arrowHead)'><animate attributeName='stroke-dashoffset' values='0;-240' dur='1.8s' repeatCount='indefinite'/></path>")
        x += node_w + gap
    svg_parts.append("</svg>")
    return ''.join(svg_parts)


def visualize_flow(mode: str, bits: str, key: str):
    if mode == "加密":
        steps, msg = build_flow_steps_encrypt(bits, key)
    else:
        steps, msg = build_flow_steps_decrypt(bits, key)
    if steps is None:
        return f"<div style='color:#ef4444'>{msg}</div>", f"状态：{msg}"
    svg = render_flow_svg(steps)
    md = "\n".join([f"- {name}: `{bits}`" for name, bits in steps])
    return svg, f"状态：{msg}\n\n{md}"


def build_interface():
    theme = gr.themes.Soft(primary_hue=gr.themes.colors.indigo, secondary_hue=gr.themes.colors.pink)
    css = """
    body { background: linear-gradient(135deg, #0f172a 0%, #1f2937 100%); }
    .gradio-container { max-width: 1100px; margin: auto; }
    .gr-box { border-radius: 14px !important; }
    button { border-radius: 12px !important; }
    textarea, input { border-radius: 10px !important; }
    """
    with gr.Blocks(title="S-DES 加解密演示", theme=theme, css=css) as demo:
        gr.Markdown("# ✨ S-DES 加解密演示\n一个更现代的界面，支持 8-bit 二进制与 ASCII 文本加解密，并提供流程可视化。")

        with gr.Tab("Binary 8-bit"):
            gr.Markdown("输入 8 位二进制字符串和 10 位二进制密钥。加密与解密分为两个独立面板，便于分别测试。")
            with gr.Row():
                with gr.Column():
                    gr.Markdown("#### 加密")
                    plaintext_in = gr.Textbox(label="明文 (8-bit)", value="10111001", max_lines=1)
                    key_in = gr.Textbox(label="密钥 (10-bit)", value="1000101010", max_lines=1)
                    enc_btn = gr.Button("加密", variant="primary")
                    binary_enc_out = gr.Textbox(label="密文 (8-bit)", interactive=False)
                    status_msg_enc = gr.Markdown("状态：待操作")
                with gr.Column():
                    gr.Markdown("#### 解密")
                    ciphertext_in = gr.Textbox(label="密文 (8-bit)", value="01011000", max_lines=1)
                    key_in2 = gr.Textbox(label="密钥 (10-bit)", value="1000101010", max_lines=1)
                    dec_btn = gr.Button("解密", variant="secondary")
                    binary_dec_out = gr.Textbox(label="明文 (8-bit)", interactive=False)
                    status_msg_dec = gr.Markdown("状态：待操作")

            enc_btn.click(fn=do_encrypt_binary, inputs=[plaintext_in, key_in], outputs=[binary_enc_out, status_msg_enc])
            dec_btn.click(fn=do_decrypt_binary, inputs=[ciphertext_in, key_in2], outputs=[binary_dec_out, status_msg_dec])

        with gr.Tab("ASCII"):
            gr.Markdown("每个字符作为一个 8-bit 分组处理。为了显示安全，提供十六进制视图。")
            with gr.Row():
                ascii_in = gr.Textbox(label="ASCII 文本", value="Hello", lines=2)
                ascii_key = gr.Textbox(label="密钥 (10-bit)", value="1000101010", max_lines=1)
            with gr.Row():
                enc_btn2 = gr.Button("加密 (输出原始与Hex)", variant="primary")
            with gr.Row():
                ascii_enc_raw = gr.Textbox(label="密文 (Raw，可能含不可见字符)", lines=2)
                ascii_enc_hex = gr.Textbox(label="密文 Hex 表示", lines=2)
            status_msg2 = gr.Markdown("状态：待操作")

            enc_btn2.click(fn=do_encrypt_ascii, inputs=[ascii_in, ascii_key], outputs=[ascii_enc_raw, ascii_enc_hex, status_msg2])

            gr.Markdown("---")
            gr.Markdown("解密支持输入 Raw 或 Hex（选择你要解密的格式）：")
            with gr.Row():
                dec_is_hex = gr.Checkbox(label="输入为 Hex", value=False)
            with gr.Row():
                ascii_dec_key = gr.Textbox(label="密钥 (10-bit)", value="1000101010", max_lines=1)
            with gr.Row():
                ascii_dec_in = gr.Textbox(label="待解密文本 (Raw 或 Hex)", lines=2)
                dec_btn2 = gr.Button("解密 (输出原始与Hex)")
            with gr.Row():
                ascii_dec_raw = gr.Textbox(label="解密后原文 (Raw)", lines=2)
                ascii_dec_hex = gr.Textbox(label="解密后原文 Hex 表示", lines=2)

            dec_btn2.click(fn=do_decrypt_ascii, inputs=[ascii_dec_in, ascii_dec_key, dec_is_hex], outputs=[ascii_dec_raw, ascii_dec_hex, status_msg2])

        with gr.Tab("流程可视化"):
            gr.Markdown("选择加密或解密，输入 8-bit 数据与 10-bit 密钥，生成步骤流程图（SVG）与步骤列表。")
            with gr.Row():
                flow_mode = gr.Dropdown(["加密", "解密"], value="加密", label="模式")
                flow_bits = gr.Textbox(label="数据 (8-bit)", value="10111001", max_lines=1)
                flow_key = gr.Textbox(label="密钥 (10-bit)", value="1000101010", max_lines=1)
                flow_btn = gr.Button("生成流程图", variant="primary")
            with gr.Row():
                flow_svg = gr.HTML()
                flow_steps_md = gr.Markdown()
            flow_btn.click(fn=visualize_flow, inputs=[flow_mode, flow_bits, flow_key], outputs=[flow_svg, flow_steps_md])

        gr.Markdown("注：ASCII 模式的 Raw 输出可能包含不可打印字符；Hex 视图用于安全展示与复制。")
    return demo


if __name__ == "__main__":
    app = build_interface()
    app.launch(server_name="127.0.0.1", server_port=7861, share=False)