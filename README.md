# mixamo-mcp

Playwright tabanlı [Mixamo](https://www.mixamo.com) otomasyonu: CLI operatörü + Claude Code için MCP server.

## Linux kurulumu

```bash
cd /home/toprak/toprak/personel/mixamo-mcp

# Sanal ortam (Python 3.11 önerilir)
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt

# Chromium motoru
.venv/bin/python -m playwright install chromium
```

Alternatif (uv yoksa):

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
```

## Bir kez giriş yap

```bash
.venv/bin/python login.py
```

Açılan görünür Chromium penceresinde Adobe/Mixamo hesabınla giriş yap. Oturum `browser_profile/` içine kaydedilir ve sonraki çalıştırmalarda kullanılır.

## CLI kullanımı

```bash
.venv/bin/python main.py
```

| Komut | Açıklama |
|---|---|
| `list [query]` | Animasyonları listele, isteğe bağlı arama |
| `select <id>` | ID ile animasyon seç |
| `set inplace true/false` | In-place aç/kapat |
| `set mirror true/false` | Mirror aç/kapat |
| `set overdrive <0-100>` | Overdrive slider |
| `set arm-space <0-100>` | Character arm-space |
| `upload <path>` | Karakter yükle (fbx/obj/zip) |
| `next` / `back` / `close` | Auto-Rigger adımları |
| `download <path> [format=fbx_unity] [skin=false] [fps=30]` | Animasyonu indir |
| `status` | Ekran ve animasyon durumu |
| `quit` | Çık |

## MCP server (Claude Code / OpenCode)

Repo'daki `.mcp.json` zaten Linux path'leriyle ayarlı:

```json
{
  "mcpServers": {
    "mixamo": {
      "command": "/home/toprak/toprak/personel/mixamo-mcp/.venv/bin/python",
      "args": ["/home/toprak/toprak/personel/mixamo-mcp/mcp_server.py"]
    }
  }
}
```

OpenCode için aynı server `~/.config/opencode/opencode.json` içinde `mcp.mixamo` olarak tanımlı. Kod değişikliğinden sonra server'ı `/mcps` ile reconnect etmek gerekir.

| Tool | Açıklama |
|---|---|
| `status()` | Ekran, karakter, animasyon, parametreler |
| `list_animations(query)` | Animasyon ara/list ele |
| `select_animation(id)` | ID ile animasyon seç |
| `set_param(name, value)` | inplace / mirror / overdrive / arm-space / trim / trim_start / trim_end |
| `upload_character(path)` | Auto-Rigger'a karakter yükle |
| `download_animation(path, format, skin, fps)` | Animasyonu indir |
| `confirm_review()` | Auto-Rigger Next adımı |
| `close_upload_modal()` | Yükleme modalını kapat |

İndirme formatları: `fbx_unity` (varsayılan), `fbx`, `fbx_ascii`, `fbx_7.4`, `fbx_6.1`, `collada`.

## Doğrulanmış örnek

Linux + Chromium üzerinde uçtan uca test edilen akış:

```
status()                                  → logged_in: True, character: X Bot
list_animations("idle")                   → 507 sonuç; 117780901 = Idle (Standing Idle)
select_animation("117780901")             → settings panel render edilir
set_param("overdrive", "75")              → gerçek klavye girdisiyle set edilir
download_animation("/tmp/idle.fbx")       → Kaydara FBX 7.4, ~770 KB
```

`walking` gibi root-motion animasyonlarda `inplace` kontrolü de görünür ve `set_param("inplace", "true")` çalışır; `idle` gibi animasyonlarda tool bunu açıkça bildirir.

## Notlar

- `main.py`, `login.py` ve `mcp_server.py` aynı browser profilini kullanır; aynı anda sadece biri çalışmalı.
- Mixamo arayüzü güncellenirse CSS selector'ları (`screens/*.py`, `mcp_server.py`) güncellenmesi gerekebilir.
- `inplace` kontrolü Mixamo'da sadece root-motion'lu animasyonlarda (ör. yürüyüş) gösterilir; diğer animasyonlarda tool bunu açıkça bildirir.
- Slider'lar React kontrollü olduğundan değerler gerçek klavye girdisiyle set edilir; JS value setter'ı sıfırlanıyor.
- `mcp` 1.x ve 2.x desteklenir (FastMCP / MCPServer otomatik seçilir).
