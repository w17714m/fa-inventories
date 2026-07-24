document.addEventListener('click', async (event) => {
  const target = event.target;
  if (!(target instanceof HTMLElement)) return;
  const productId = target.getAttribute('data-delete-id');
  if (!productId) return;
  const apiKey = target.getAttribute('data-api-key') || 'demo-secret';
  const confirmed = window.confirm('Eliminar producto?');
  if (!confirmed) return;
  const response = await fetch(`/api/inventory/products/${productId}`, {
    method: 'DELETE',
    headers: { 'X-API-Key': apiKey },
  });
  if (response.status === 204) {
    window.location.href = '/';
    return;
  }
  window.alert('No se pudo eliminar: ' + response.status);
});