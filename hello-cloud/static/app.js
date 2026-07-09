async function loadStatus() {
  const refreshBtn = document.getElementById('refresh-btn');
  refreshBtn.disabled = true;

  const start = performance.now();
  try {
    const response = await fetch('/api/status', { cache: 'no-store' });
    const data = await response.json();
    const roundTripMs = Math.round(performance.now() - start);

    setField('server_ip', data.server_ip);
    setField('region', data.region);
    setField('your_ip', data.your_ip);
    setField('hostname', data.hostname);
    setField('instance_id', data.instance_id);
    setField('latency', `${roundTripMs} ms`);

    document.getElementById('last-updated').textContent =
      `Last updated ${new Date().toLocaleTimeString()}`;
    document.getElementById('server-processing-note').textContent =
      `Server-side processing time for this request: ${data.server_processing_ms} ms`;
  } catch (err) {
    document.getElementById('last-updated').textContent = 'Failed to load status';
    console.error('Failed to load /api/status', err);
  } finally {
    refreshBtn.disabled = false;
  }
}

function setField(field, value) {
  const el = document.querySelector(`[data-field="${field}"]`);
  if (el) {
    el.textContent = value;
  }
}

document.getElementById('refresh-btn').addEventListener('click', loadStatus);
loadStatus();
