import json
from pathlib import Path

ROOT = Path(r"c:\Users\USER\OneDrive\Desktop\VS Code Files\To Get Hired")
data = json.loads((ROOT / "applications" / "deloitte_files_b64.json").read_text())

js = r"""
function b64ToFile(b64, name, mime) {
  const bin = atob(b64);
  const arr = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
  return new File([arr], name, { type: mime });
}
function setInputFile(id, b64, name, mime) {
  const input = document.getElementById(id);
  if (!input) return 'missing:' + id;
  const file = b64ToFile(b64, name, mime);
  const dt = new DataTransfer();
  dt.items.add(file);
  input.files = dt.files;
  input.dispatchEvent(new Event('change', { bubbles: true }));
  input.dispatchEvent(new Event('input', { bubbles: true }));
  return 'ok:' + id + ':' + file.name + ':' + file.size;
}
"""

for key, fid, fname in [
    ("cv", "901", "Kavshik_Sai_Resume.pdf"),
    ("cover", "902", "Kavshik_Sai_Deloitte_Cover_Letter.pdf"),
]:
    chunk_size = 50000
    b64 = data[key]
    chunks = [b64[i : i + chunk_size] for i in range(0, len(b64), chunk_size)]
    lines = [js, f"window.__{key}Chunks = {json.dumps(chunks)};", f"window.__{key}B64 = window.__{key}Chunks.join('');"]
    lines.append(
        f"setInputFile('{fid}', window.__{key}B64, '{fname}', 'application/pdf');"
    )
    out = ROOT / "applications" / f"inject_{key}.js"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(out, out.stat().st_size)
