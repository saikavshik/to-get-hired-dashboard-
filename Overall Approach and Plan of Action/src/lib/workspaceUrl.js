/**
 * Maps workspace-relative paths to hosted /workspace/ URLs (built into public/workspace/).
 */
export function workspaceUrl(rel) {
  const clean = (rel || '').replace(/^(\.\.\/)+/, '').replace(/^\//, '');
  if (!clean) return '/workspace/';
  return `/workspace/${clean.split('/').map(encodeURIComponent).join('/')}`;
}
