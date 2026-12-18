document.addEventListener("DOMContentLoaded", function () {
  const btnGeo = document.getElementById("btn-geolocalizacao");
  const statusGeo = document.getElementById("geo-status");

  if (!btnGeo || !statusGeo) return;

  // Coordenadas aproximadas do IFRN Campus Caicó
  const IFRN_LAT = -6.4623;
  const IFRN_LON = -37.0981;

  function calcularDistanciaKm(lat1, lon1, lat2, lon2) {
    const R = 6371;
    const dLat = ((lat2 - lat1) * Math.PI) / 180;
    const dLon = ((lon2 - lon1) * Math.PI) / 180;
    const a =
      Math.sin(dLat / 2) * Math.sin(dLat / 2) +
      Math.cos((lat1 * Math.PI) / 180) *
        Math.cos((lat2 * Math.PI) / 180) *
        Math.sin(dLon / 2) *
        Math.sin(dLon / 2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    return R * c;
  }

  btnGeo.addEventListener("click", function () {
    if (!navigator.geolocation) {
      statusGeo.textContent = "Seu navegador não suporta a API Geolocation.";
      return;
    }

    statusGeo.textContent = "Obtendo localização...";
    navigator.geolocation.getCurrentPosition(
      function (pos) {
        const lat = pos.coords.latitude;
        const lon = pos.coords.longitude;
        const dist = calcularDistanciaKm(lat, lon, IFRN_LAT, IFRN_LON).toFixed(2);
        statusGeo.innerHTML =
          "Localização obtida (" +
          lat.toFixed(4) +
          ", " +
          lon.toFixed(4) +
          ") — aproximadamente <strong>" +
          dist +
          " km</strong> do IFRN Campus Caicó.";
      },
      function () {
        statusGeo.textContent =
          "Não foi possível obter sua localização. Verifique a permissão no navegador.";
      }
    );
  });
});
