export default function LinkToWindowsGuide({ compact = false }) {
  return (
    <div className={`link-windows-guide${compact ? ' compact' : ''}`}>
      <h3>Link to Windows — PC clipboard → phone</h3>
      <ol>
        <li>Install <a href="https://www.microsoft.com/en-us/windows/sync-across-your-devices" target="_blank" rel="noopener noreferrer">Phone Link</a> on your PC</li>
        <li>Install <strong>Link to Windows</strong> on your Android phone</li>
        <li>Pair both devices with the same Microsoft account</li>
        <li>In Phone Link → Settings → enable <strong>Clipboard sync</strong></li>
        <li>Use <strong>Copy</strong> on any phone number here, then paste in WhatsApp on your phone</li>
      </ol>
    </div>
  );
}
