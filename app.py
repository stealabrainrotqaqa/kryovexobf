from flask import Flask, request, jsonify, render_template_string, send_from_directory
import base64
import random
import string
import os

app = Flask(__name__)

BASE85_CHARS = list("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~")

HTML_PAGE = """<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" type="image/png" sizes="64x64" href="/icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg-main: #090b10;
      --bg-panel: #10141d;
      --bg-card: #141924;
      --bg-inset: #0b0e15;
      --border: #1e2636;
      --border-glow: rgba(56, 189, 248, 0.45);
      --text: #eef2f7;
      --muted: #8b9bb4;
      --accent: #38bdf8;
      --accent-2: #818cf8;
      --ok: #34d399;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      background:
        radial-gradient(circle at 12% 8%, rgba(56, 189, 248, 0.08), transparent 36%),
        radial-gradient(circle at 88% 15%, rgba(129, 140, 248, 0.08), transparent 38%),
        var(--bg-main);
      color: var(--text);
      font-family: "Plus Jakarta Sans", system-ui, sans-serif;
    }

    .shell {
      display: grid;
      grid-template-columns: 248px 1fr;
      min-height: 100vh;
    }

    .sidebar {
      background: var(--bg-panel);
      border-right: 1px solid var(--border);
      padding: 18px 14px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 16px;
    }

    .brand-box {
      display: flex;
      align-items: center;
      gap: 11px;
      padding: 8px 10px 16px;
      border-bottom: 1px solid var(--border);
    }

    .brand-icon {
      width: 40px;
      height: 40px;
      border-radius: 12px;
      object-fit: cover;
      border: 1px solid rgba(56, 189, 248, 0.35);
      box-shadow: 0 0 16px rgba(56, 189, 248, 0.2);
    }

    .brand-title {
      font-family: "Fredoka", sans-serif;
      font-size: 18px;
      font-weight: 700;
      letter-spacing: 0.4px;
      line-height: 1.1;
    }

    .brand-sub {
      font-size: 11px;
      color: var(--muted);
      font-weight: 600;
      letter-spacing: 0.06em;
      text-transform: uppercase;
    }

    .nav-group-label {
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--muted);
      padding: 12px 12px 6px;
      margin: 0;
    }

    .nav-btn {
      width: 100%;
      border: 1px solid transparent;
      background: transparent;
      color: var(--muted);
      padding: 10px 12px;
      border-radius: 11px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-family: "Plus Jakarta Sans", sans-serif;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      transition: 0.15s ease;
      text-align: left;
      margin-bottom: 4px;
    }

    .nav-btn:hover {
      background: rgba(255, 255, 255, 0.03);
      color: var(--text);
    }

    .nav-btn.active {
      background: rgba(56, 189, 248, 0.11);
      border-color: rgba(56, 189, 248, 0.35);
      color: var(--text);
      box-shadow: inset 0 0 14px rgba(56, 189, 248, 0.08);
    }

    .pill {
      font-size: 10px;
      padding: 2px 7px;
      border-radius: 999px;
      background: rgba(52, 211, 153, 0.14);
      color: var(--ok);
      border: 1px solid rgba(52, 211, 153, 0.3);
      font-weight: 700;
    }

    .profile-card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 12px;
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .profile-avatar {
      width: 36px;
      height: 36px;
      border-radius: 10px;
      object-fit: cover;
      border: 1px solid #2b3852;
    }

    .profile-name { font-size: 13px; font-weight: 700; }
    .profile-role { font-size: 11px; color: var(--muted); }

    .main-area {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }

    .topbar {
      height: 62px;
      border-bottom: 1px solid var(--border);
      background: rgba(16, 20, 29, 0.8);
      backdrop-filter: blur(10px);
      padding: 0 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .status-chip {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 12px;
      border-radius: 999px;
      background: var(--bg-card);
      border: 1px solid var(--border);
      font-size: 12px;
      font-weight: 600;
      color: var(--ok);
      margin-left: auto;
    }

    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--ok);
      box-shadow: 0 0 8px var(--ok);
    }

    .content {
      padding: 20px 24px 28px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      flex: 1;
    }

    .view { display: none; flex-direction: column; gap: 16px; }
    .view.active { display: flex; }

    .toolbar {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 12px 14px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .toolbar-left, .toolbar-right {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
    }

    label.lbl {
      font-size: 12px;
      font-weight: 700;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }

    select {
      background: var(--bg-inset);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 8px 12px;
      font-size: 13px;
      font-family: "Plus Jakarta Sans", sans-serif;
      outline: none;
    }

    select:focus {
      border-color: var(--accent);
      box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.14);
    }

    .btn {
      border: 1px solid var(--border);
      background: var(--bg-card);
      color: var(--text);
      border-radius: 10px;
      padding: 9px 14px;
      font-size: 13px;
      font-weight: 700;
      font-family: "Plus Jakarta Sans", sans-serif;
      cursor: pointer;
      transition: 0.15s ease;
    }

    .btn:hover {
      border-color: #33425e;
      background: #1b2232;
    }

    .btn-primary {
      background: linear-gradient(135deg, var(--accent), var(--accent-2));
      color: #07090e;
      border: none;
      box-shadow: 0 4px 18px rgba(56, 189, 248, 0.25);
    }

    .btn-primary:hover {
      filter: brightness(1.08);
    }

    .editors {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      min-height: 440px;
    }

    @media (max-width: 920px) {
      .shell { grid-template-columns: 1fr; }
      .sidebar { border-right: none; border-bottom: 1px solid var(--border); }
      .editors { grid-template-columns: 1fr; }
    }

    .panel {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 14px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      transition: border-color 0.2s ease;
    }

    .panel:focus-within {
      border-color: var(--border-glow);
    }

    .panel-head {
      padding: 11px 16px;
      background: var(--bg-card);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.05em;
      color: var(--muted);
    }

    .panel-title-wrap {
      display: flex;
      align-items: center;
      gap: 8px;
      color: var(--text);
    }

    .badge-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
    }

    .badge-in { background: var(--accent); }
    .badge-out { background: var(--ok); }

    textarea {
      flex: 1;
      width: 100%;
      background: var(--bg-inset);
      color: var(--text);
      border: 0;
      padding: 16px;
      resize: none;
      outline: none;
      font-family: "JetBrains Mono", monospace;
      font-size: 13px;
      line-height: 1.55;
    }

    .footer-bar {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 10px 16px;
      font-size: 13px;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .card-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 14px;
    }

    .info-card {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .info-card h3 {
      margin: 0;
      font-family: "Fredoka", sans-serif;
      font-size: 16px;
    }

    .info-card p {
      margin: 0;
      font-size: 13px;
      color: var(--muted);
      line-height: 1.45;
    }
  </style>
</head>
<body>
  <div class="shell">
    <aside class="sidebar">
      <div>
        <div class="brand-box">
          <img class="brand-icon" src="/icon.png" alt="KRYOVEX icon" width="64" height="64">
          <div>
            <div class="brand-title">KRYOVEX</div>
            <div class="brand-sub">Luau Studio v2</div>
          </div>
        </div>

        <p class="nav-group-label">Çalışma Alanı</p>
        <button class="nav-btn active" data-tab="obfuscator" type="button">
          <span>Obfuscator</span>
          <span class="pill">AKTİF</span>
        </button>
        <button class="nav-btn" data-tab="presets" type="button">
          <span>Ayarlar</span>
        </button>
      </div>

      <div class="profile-card">
        <img class="profile-avatar" src="/icon.png" alt="Local Workspace" width="64" height="64">
        <div>
          <div class="profile-name">Local Workspace</div>
          <div class="profile-role">Unlimited · No Login</div>
        </div>
      </div>
    </aside>

    <div class="main-area">
      <header class="topbar">
        <div class="status-chip">
          <span class="dot"></span>
          <span>Engine Online</span>
        </div>
      </header>

      <main class="content">
        <section class="view active" id="tab-obfuscator">
          <div class="toolbar">
            <div class="toolbar-left">
              <label class="lbl" for="target">Hedef</label>
              <select id="target">
                <option value="luau">Luau / Roblox</option>
                <option value="fivem">FiveM</option>
                <option value="lua51">Lua 5.1</option>
              </select>
            </div>

            <div class="toolbar-right">
              <button class="btn btn-primary" id="runBtn" type="button">Kodu Koru ↗</button>
              <button class="btn" id="copyBtn" type="button">Kopyala</button>
              <button class="btn" id="downloadBtn" type="button">.lua İndir</button>
              <button class="btn" id="clearBtn" type="button">Temizle</button>
            </div>
          </div>

          <div class="editors">
            <div class="panel">
              <div class="panel-head">
                <div class="panel-title-wrap">
                  <span class="badge-dot badge-in"></span>
                  <span>KAYNAK KOD</span>
                </div>
                <span id="inCount">0 karakter</span>
              </div>
              <textarea id="source" spellcheck="false">local function selam(isim)
    return "Merhaba, " .. isim
end

print(selam("Kryovex"))</textarea>
            </div>

            <div class="panel">
              <div class="panel-head">
                <div class="panel-title-wrap">
                  <span class="badge-dot badge-out"></span>
                  <span>KORUNMUŞ ÇIKTI</span>
                </div>
                <span id="outCount">0 karakter</span>
              </div>
              <textarea id="output" spellcheck="false" readonly placeholder="Korunan kod burada oluşturulacak..."></textarea>
            </div>
          </div>

          <div class="footer-bar">
            <span id="statusText">Hazır — Kaynak kodu girip "Kodu Koru" butonuna tıkla.</span>
          </div>
        </section>

        <section class="view" id="tab-presets">
          <div class="card-grid">
            <div class="info-card">
              <h3>Rastgele Değişken & Durum Üretimi</h3>
              <p>Her çalıştırmada yeni rastgele değişken adları, zincir anahtarları ve durum (state) sayıları üretilir.</p>
            </div>
            <div class="info-card">
              <h3>Solara & Delta Uyumluluğu</h3>
              <p>Özel Base85 alfabe eşlemesi, <code>bit32.bxor</code> + yedek XOR ve <code>loadstring</code> ile çalışır.</p>
            </div>
          </div>
        </section>
      </main>
    </div>
  </div>

  <script>
    const tabs = document.querySelectorAll(".nav-btn");
    const views = document.querySelectorAll(".view");

    tabs.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.dataset.tab;
        tabs.forEach((b) => b.classList.toggle("active", b === btn));
        views.forEach((v) => v.classList.toggle("active", v.id === "tab-" + target));
      });
    });

    const sourceEl = document.getElementById("source");
    const outputEl = document.getElementById("output");
    const targetEl = document.getElementById("target");
    const runBtn = document.getElementById("runBtn");
    const copyBtn = document.getElementById("copyBtn");
    const downloadBtn = document.getElementById("downloadBtn");
    const clearBtn = document.getElementById("clearBtn");
    const statusText = document.getElementById("statusText");
    const inCount = document.getElementById("inCount");
    const outCount = document.getElementById("outCount");

    function refreshCounts() {
      inCount.textContent = `${sourceEl.value.length} karakter`;
      outCount.textContent = `${outputEl.value.length} karakter`;
    }

    sourceEl.addEventListener("input", refreshCounts);
    refreshCounts();

    runBtn.addEventListener("click", async () => {
      if (!sourceEl.value.trim()) {
        statusText.textContent = "Önce kaynak kod girmen gerekiyor.";
        return;
      }
      runBtn.disabled = true;
      statusText.textContent = "Kod işleniyor...";
      try {
        const res = await fetch("/api/build", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            code: sourceEl.value,
            target: targetEl.value
          })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "İşlem başarısız");
        outputEl.value = data.output;
        refreshCounts();
        statusText.textContent = `Tamamlandı (${data.target}) — Key: ${data.key}`;
      } catch (err) {
        statusText.textContent = "Hata: " + err.message;
      } finally {
        runBtn.disabled = false;
      }
    });

    copyBtn.addEventListener("click", async () => {
      if (!outputEl.value) return;
      await navigator.clipboard.writeText(outputEl.value);
      statusText.textContent = "Çıktı panoya kopyalandı.";
    });

    downloadBtn.addEventListener("click", () => {
      if (!outputEl.value) return;
      const blob = new Blob([outputEl.value], { type: "text/plain;charset=utf-8" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "protected.lua";
      a.click();
      URL.revokeObjectURL(a.href);
    });

    clearBtn.addEventListener("click", () => {
      sourceEl.value = "";
      outputEl.value = "";
      refreshCounts();
      statusText.textContent = "Editör temizlendi.";
    });
  </script>
</body>
</html>
"""


def make_ident(length: int = 5) -> str:
    first = random.choice(string.ascii_letters)
    rest = "".join(random.choices(string.ascii_letters + string.digits, k=max(1, length - 1)))
    return f"{first}{rest}"


def make_junk_locals_grouped(total_chars: int = 35000) -> str:
    if total_chars <= 0:
        return ""
    pool = string.ascii_letters + string.digits + "_"
    parts = []
    remaining = total_chars

    while remaining > 0:
        count = random.randint(2, 7)
        names = []
        for _ in range(count):
            name_len = random.randint(3, 12)
            first = random.choice(string.ascii_letters)
            rest = "".join(random.choices(pool, k=name_len - 1))
            names.append(f"{first}{rest}")

        stmt = "local " + ",".join(names) + " "
        if len(stmt) > remaining:
            avail = remaining - len("local  ")
            if avail >= 2:
                first = random.choice(string.ascii_letters)
                rest = "".join(random.choices(pool, k=avail - 1))
                stmt = f"local {first}{rest} "
            else:
                break
        parts.append(stmt)
        remaining -= len(stmt)

    return "".join(parts)


def build_protected_lua(code: str, target: str = "luau") -> tuple[str, int]:
    raw = code.encode("utf-8")
    k1 = random.randint(19, 239)
    k2 = random.randint(19, 239)
    salt = random.randint(3, 29)

    enc_bytes = bytearray()
    for i, b in enumerate(raw):
        prev_plain = raw[i - 1] if i > 0 else 0
        m1 = (k1 + i * salt) & 0xFF
        m2 = (prev_plain ^ k2) & 0xFF
        enc_bytes.append(((b ^ m2) + m1) & 0xFF)

    b85_std = base64.b85encode(bytes(enc_bytes)).decode("ascii")

    shuffled = BASE85_CHARS[:]
    random.shuffle(shuffled)
    custom_alpha = "".join(shuffled)
    std_to_custom = {std: cust for std, cust in zip(BASE85_CHARS, shuffled)}
    mapped_payload = "".join(std_to_custom[ch] for ch in b85_std)
    pad_char = shuffled[-1]

    safe_payload = mapped_payload.replace("\\", "\\\\").replace('"', '\\"')
    safe_alpha = custom_alpha.replace("\\", "\\\\").replace("'", "\\'")
    safe_pad = pad_char.replace("\\", "\\\\").replace("'", "\\'")

    v_buf = make_ident(5)
    v_idx = make_ident(4)
    v_st = make_ident(4)
    v_xor = make_ident(4)
    v_acc = make_ident(4)
    v_rem = make_ident(4)
    v_nbytes = make_ident(4)
    v_exec = make_ident(4)
    v_fn = make_ident(4)
    v_alpha = make_ident(4)
    v_map = make_ident(4)
    v_raw = make_ident(4)
    v_prev = make_ident(4)
    v_m1 = make_ident(4)
    v_m2 = make_ident(4)
    v_dec = make_ident(4)

    s1, s2, s3, s4 = random.sample(range(1000, 9999), 4)

    junk_a = make_junk_locals_grouped(35000)
    junk_b = make_junk_locals_grouped(35000)

    header = "-- this was generated using KryovexOBF at https://kryovexobf.vercel.app"
    lua_out = (
        f"{header}\n"
        f"return (function(...) "
        f"local {v_buf}={{}} local {v_idx}=1 local {v_st}={s1} "
        f"local function {v_xor}(a,b) "
        f"if bit32 and bit32.bxor then return bit32.bxor(a,b) end "
        f"local r,p=0,1 while a>0 or b>0 do "
        f"local x,y=a%2,b%2 if x~=y then r=r+p end "
        f"a,b,p=math.floor(a/2),math.floor(b/2),p*2 end return r end "
        f"local {v_alpha}='{safe_alpha}' "
        f"local {v_map}={{}} for k=1,#{v_alpha} do {v_map}[{v_alpha}:sub(k,k)]=k-1 end "
        f"{junk_a}"
        f'local {v_raw}="{safe_payload}" '
        f"while {v_st}~=0 do "
        f"if {v_st}=={s1} then "
        f"{junk_b}"
        f"while {v_idx}<=#{v_raw} do "
        f"local {v_rem}=math.min(5,#{v_raw}-{v_idx}+1) local {v_acc}=0 "
        f"for j=1,5 do local ch=(j<={v_rem}) and {v_raw}:sub({v_idx}+j-1,{v_idx}+j-1) or '{safe_pad}' {v_acc}={v_acc}*85+({v_map}[ch] or 0) end "
        f"local {v_nbytes}={v_rem}-1 "
        f"for k=1,{v_nbytes} do "
        f"local byte=math.floor({v_acc}/(256^(4-k)))%256 "
        f"local pos=#{v_buf} "
        f"local {v_prev}=(pos>0) and string.byte({v_buf}[pos]) or 0 "
        f"local {v_m1}=({k1}+pos*{salt})%256 "
        f"local {v_m2}={v_xor}({v_prev},{k2})%256 "
        f"local {v_dec}={v_xor}((byte-{v_m1})%256,{v_m2})%256 "
        f"{v_buf}[pos+1]=string.char({v_dec}) end "
        f"{v_idx}={v_idx}+5 end {v_st}={s2} "
        f"elseif {v_st}=={s3} then "
        f"{v_st}={s2} "
        f"elseif {v_st}=={s4} then "
        f"{v_st}={s1} "
        f"elseif {v_st}=={s2} then "
        f"local {v_exec}=loadstring or load "
        f"{v_st}=0 "
        f"if {v_exec} then "
        f"local {v_fn},err={v_exec}(table.concat({v_buf})) "
        f"if {v_fn} then return {v_fn}(...) elseif warn then warn(tostring(err)) end "
        f"end "
        f"end end end)(...)"
    )
    return lua_out, k1


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/icon.png")
def serve_icon():
    if os.path.exists("icon.png"):
        return send_from_directory(".", "icon.png", mimetype="image/png")
    return "Icon not found", 404


@app.route("/api/build", methods=["POST"])
def api_build():
    data = request.get_json(silent=True) or {}
    code = data.get("code", "")
    target = data.get("target", "luau")
    if not code.strip():
        return jsonify({"error": "Kaynak kod boş olamaz."}), 400
    out, key = build_protected_lua(code, target)
    return jsonify({"output": out, "target": target, "key": key})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
