// ===============================
// CARTE INTERACTIVE OAD-AEP YAOUNDÉ
// ===============================

// Création de la carte
var map = L.map('map').setView([3.8667, 11.5167], 12);

// Fond de carte OpenStreetMap
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 20,
    attribution: '&copy; OpenStreetMap'
}).addTo(map);

// Contrôle de zoom
L.control.zoom({ position: 'bottomright' }).addTo(map);

// Échelle
L.control.scale({ position: 'bottomright', metric: true, imperial: false }).addTo(map);

// ===============================
// STYLES DES COUCHES (couleurs)
// ===============================
var couleurs = {
    'Yaoundé limite': { color: '#FF0000', weight: 3, fillOpacity: 0.1 },
    'Canalisation': { color: '#0066CC', weight: 2, fillOpacity: 0 },
    'desservie': { color: '#00CC66', weight: 2, fillOpacity: 0.2 },
    'Forage': { color: '#FF6600', weight: 2, fillOpacity: 0.3 },
    'Reservoir': { color: '#9900CC', weight: 2, fillOpacity: 0.3 },
    'Station de pompage': { color: '#FF0066', weight: 2, fillOpacity: 0.3 },
    'TrYaoundé': { color: '#FFCC00', weight: 2, fillOpacity: 0.2 },
    'Région du centre': { color: '#00AAAA', weight: 2, fillOpacity: 0.1 }
};

// ===============================
// CHARGEMENT DES GEOJSON
// ===============================
function chargerCouche(nomFichier, nomCouche) {
    var url = '/static/geojson/' + nomFichier;
    
    fetch(url)
        .then(response => {
            if (!response.ok) {
                throw new Error('HTTP ' + response.status + ' - Fichier non trouvé');
            }
            return response.json();
        })
        .then(data => {
            var style = couleurs[nomCouche] || { color: '#888888', weight: 2 };
            
            var couche = L.geoJSON(data, {
                style: {
                    color: style.color,
                    weight: style.weight,
                    fillOpacity: style.fillOpacity,
                    fillColor: style.color
                },
                onEachFeature: function(feature, layer) {
                    var props = feature.properties || {};
                    var html = '<b>' + nomCouche + '</b><br>';
                    for (var key in props) {
                        if (props[key] !== null && props[key] !== undefined) {
                            html += '<b>' + key + ' :</b> ' + props[key] + '<br>';
                        }
                    }
                    layer.bindPopup(html);
                }
            });
            
            couche.addTo(map);
            console.log('✅ Chargé : ' + nomCouche);
        })
        .catch(error => {
            console.error('❌ Erreur chargement ' + nomFichier + ' :', error);
        });
}

// ===============================
// CHARGEMENT DE TOUTES VOS COUCHES
// (Avec les noms EXACTS de vos fichiers)
// ===============================
chargerCouche("Yaoundé limite.geojson", "Yaoundé limite");
chargerCouche("Canalisation.geojson", "Canalisation");
chargerCouche("desservie.geojson", "desservie");
chargerCouche("Forage.geojson", "Forage");              // ← Attention au F majuscule
chargerCouche("Reservoir.geojson", "Reservoir");
chargerCouche("Station de pompage.geojson", "Station de pompage");
chargerCouche("TrYaoundé.geojson", "TrYaoundé");
chargerCouche("Région du centre.geojson", "Région du centre");

// ===============================
// LÉGENDE
// ===============================
var legend = L.control({ position: 'bottomleft' });

legend.onAdd = function() {
    var div = L.DomUtil.create('div', 'legend-custom');
    div.style.background = 'white';
    div.style.padding = '12px';
    div.style.borderRadius = '8px';
    div.style.boxShadow = '0 2px 10px rgba(0,0,0,0.2)';
    div.style.fontSize = '13px';
    div.style.maxWidth = '220px';
    
    var html = '<b>LÉGENDE</b><br><br>';
    for (var nom in couleurs) {
        html += '<span style="display:inline-block;width:14px;height:14px;background:' + couleurs[nom].color + ';border-radius:3px;margin-right:6px;vertical-align:middle;"></span> ' + nom + '<br>';
    }
    html += '<br><i style="font-size:11px;color:#666;">Cliquez sur un objet pour ses infos</i>';
    div.innerHTML = html;
    return div;
};

legend.addTo(map);

console.log('🗺️ Carte OAD-AEP Yaoundé chargée !');
console.log('📌 Couches disponibles : ' + Object.keys(couleurs).join(', '));