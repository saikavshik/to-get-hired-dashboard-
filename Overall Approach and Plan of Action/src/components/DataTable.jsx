import React from 'react';

export function DataTable({ columns, rows, searchKey, searchPlaceholder = 'Search…' }) {
  const [q, setQ] = React.useState('');
  const filtered = React.useMemo(() => {
    if (!q.trim() || !searchKey) return rows;
    const lower = q.toLowerCase();
    return rows.filter((r) =>
      String(r[searchKey] ?? '').toLowerCase().includes(lower) ||
      Object.values(r).some((v) => String(v).toLowerCase().includes(lower))
    );
  }, [rows, q, searchKey]);

  return (
    <>
      {searchKey && (
        <div className="search-bar">
          <input
            type="search"
            placeholder={searchPlaceholder}
            value={q}
            onChange={(e) => setQ(e.target.value)}
          />
        </div>
      )}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              {columns.map((c) => (
                <th key={c.key}>{c.label}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filtered.length === 0 ? (
              <tr>
                <td colSpan={columns.length} className="empty-state">No matches</td>
              </tr>
            ) : (
              filtered.map((row, i) => (
                <tr key={row.id ?? row.folder ?? i}>
                  {columns.map((c) => (
                    <td key={c.key}>{c.render ? c.render(row) : row[c.key]}</td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
      <p className="audit-time">{filtered.length} of {rows.length} rows</p>
    </>
  );
}
