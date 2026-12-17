/*
 * Calculateur de la page Tarifs : « Trouvez votre prix en trois questions ».
 * Les prix viennent de apps/studio/pricing.py (balise #pricing-data). Le calcul reprend
 * pricing.estimate() : les tests vérifient les deux sur les exemples du catalogue.
 */
(function (root) {
    "use strict";

    var TARIFF_INDEX = { createur: 0, entrepreneur: 1, entreprise: 2, partenaire: 2 };

    function estimate(data, s) {
        if (s.people > data.maxPeople) return { onQuote: true, reason: "people", lines: [], notes: [] };
        if (s.formula === "allinone" && s.video === "more") return { onQuote: true, reason: "video", lines: [], notes: [] };

        var hours = {};
        data.durations.forEach(function (d) { hours[d.code] = d.hours; });
        var index = TARIFF_INDEX[s.tariff];
        var duration = s.duration;
        var notes = [];
        var base;

        if (s.formula === "espace" || s.formula === "tournage") {
            if (s.surcharge && hours[duration] < data.surchargeMinHours) {
                duration = "2h";
                notes.push("Dimanche, jour férié ou après 20 h : 2 heures minimum, le tarif 2 heures s'applique.");
            }
            var table = s.formula === "espace" ? data.espace : data.tournage[String(s.cameras)];
            base = table[duration][index];
        } else {
            var row = data.allinone.filter(function (r) { return r.code === s.video; })[0];
            base = row.prices[index];
        }
        if (s.tariff === "partenaire") base = Math.floor(base * (100 - data.partnerDiscount[s.formula]) / 100);

        var lines = [["Formule", base]];
        var extra = Math.max(0, s.people - data.includedPeople);
        if (extra) lines.push([extra + (extra > 1 ? " personnes supplémentaires" : " personne supplémentaire"), extra * data.extraPerson]);
        if (s.makeup) lines.push(["Maquillage, " + s.people + " pers.", s.people * data.makeup]);
        if (s.surcharge) lines.push(["Dimanche, jour férié ou après 20 h (+" + data.surchargePercent + " %)", Math.floor(base * data.surchargePercent / 100)]);
        if (s.express && s.formula === "allinone") lines.push(["Livraison express (+" + data.expressPercent + " %)", Math.floor(base * data.expressPercent / 100)]);

        var total = lines.reduce(function (sum, line) { return sum + line[1]; }, 0);
        return { onQuote: false, lines: lines, total: total, notes: notes, duration: duration };
    }

    root.OloustreamPricing = { estimate: estimate };

    if (typeof document === "undefined") return;
    var dataNode = document.getElementById("pricing-data");
    var form = document.getElementById("pricing-calc");
    if (!dataNode || !form) return;
    var data = JSON.parse(dataNode.textContent);

    var FORMULA_NAMES = { espace: "Espace", tournage: "Tournage", allinone: "All in One" };
    var tariffNames = {};
    data.tariffs.forEach(function (t) { tariffNames[t.code] = t.name; });
    var durationLabels = {};
    data.durations.forEach(function (d) { durationLabels[d.code] = d.label; });
    var videoRows = {};
    data.allinone.forEach(function (r) { videoRows[r.code] = r; });

    var totalNode = document.getElementById("calc-total");
    var summaryNode = document.getElementById("calc-summary");
    var linesNode = document.getElementById("calc-lines");
    var notesNode = document.getElementById("calc-notes");
    var whatsappNode = document.getElementById("calc-whatsapp");
    var whatsappBase = whatsappNode.getAttribute("href").split("?")[0];

    function money(n) { return n.toLocaleString("fr-FR"); }
    function plain(n) { return money(n).replace(/[  ]/g, " "); }

    function readState() {
        var value = function (name) {
            var field = form.elements[name];
            return field ? field.value : "";
        };
        var checked = function (name) {
            var field = form.elements[name];
            return Boolean(field && field.checked);
        };
        return {
            formula: value("formula"),
            tariff: value("tariff"),
            duration: value("duration"),
            cameras: parseInt(value("cameras"), 10) || 1,
            video: value("video"),
            people: parseInt(value("people"), 10) || 1,
            decor: value("decor"),
            makeup: checked("makeup"),
            surcharge: checked("surcharge"),
            express: checked("express")
        };
    }

    function describe(s, result) {
        var parts = [FORMULA_NAMES[s.formula]];
        if (s.formula === "tournage") parts.push(s.cameras + (s.cameras > 1 ? " caméras" : " caméra"));
        if (s.formula === "allinone") {
            parts.push(s.video === "more" ? "vidéo de plus de 55 min" : "vidéo " + videoRows[s.video].label.toLowerCase());
        } else {
            parts.push(durationLabels[(result && result.duration) || s.duration].toLowerCase());
        }
        return parts.join(", ");
    }

    function toggleFields(formula) {
        form.querySelectorAll("[data-show-for]").forEach(function (node) {
            var show = node.getAttribute("data-show-for").split(" ").indexOf(formula) !== -1;
            node.hidden = !show;
        });
    }

    function render() {
        var s = readState();
        toggleFields(s.formula);
        var result = estimate(data, s);
        var people = s.people > data.maxPeople ? "plus de " + data.maxPeople : String(s.people);
        summaryNode.textContent = describe(s, result) + " · tarif " + tariffNames[s.tariff] + " · " + people + " pers. à l'image";

        linesNode.innerHTML = "";
        notesNode.innerHTML = "";
        var notes = result.notes.slice();

        if (result.onQuote) {
            totalNode.textContent = "Sur devis";
            notes.unshift(result.reason === "people"
                ? "Au-delà de " + data.maxPeople + " personnes à l'image, nous établissons un devis."
                : "Pour une vidéo de plus de 55 minutes, nous établissons un devis selon le projet.");
        } else {
            totalNode.textContent = money(result.total) + " FCFA HT";
            result.lines.forEach(function (line, i) {
                var li = document.createElement("li");
                var label = document.createElement("span");
                label.textContent = i === 0 ? describe(s, result) : line[0];
                var amount = document.createElement("strong");
                amount.textContent = money(line[1]) + " F";
                li.appendChild(label);
                li.appendChild(amount);
                linesNode.appendChild(li);
            });
            if (s.tariff === "partenaire") notes.push("Tarif Entreprise moins " + data.partnerDiscount[s.formula] + " % de remise Partenaire.");
            if (s.formula === "espace") notes.push("Caméras et technicien non compris. Caution remboursable de 50 000 FCFA à l'entrée.");
            if (s.formula === "tournage") notes.push("Prévoyez un disque ou une clé d'au moins 128 Go pour vos rushs.");
            if (s.formula === "allinone") {
                notes.push("Compris : " + videoRows[s.video].included + ". Livraison en " + videoRows[s.video].delivery + ", deux séries de corrections.");
                if (s.express) notes.push("Livraison express en 24 à 48 h, après accord du monteur.");
            }
            notes.push("Acompte de 50 % à la réservation.");
        }
        notes.forEach(function (text) {
            var li = document.createElement("li");
            li.textContent = text;
            notesNode.appendChild(li);
        });

        var options = [];
        if (s.makeup) options.push("maquillage");
        if (s.surcharge) options.push("dimanche, jour férié ou après 20 h");
        if (s.express && s.formula === "allinone") options.push("livraison express");
        var message = [
            "Bonjour l'équipe Oloustream 🎙️",
            "Je souhaite réserver le studio.",
            "• Formule : " + describe(s, result),
            "• Tarif : " + tariffNames[s.tariff],
            "• Sujet et usage de la vidéo : …",
            "• Personnes à l'image : " + people,
            "• Décor repéré : " + (s.decor || "à choisir avec vous")
        ];
        if (options.length) message.push("• Options : " + options.join(", "));
        message.push("• Jour et heure, avec une seconde possibilité : …");
        if (!result.onQuote) message.push("Estimation du site : " + plain(result.total) + " FCFA HT.");
        whatsappNode.setAttribute("href", whatsappBase + "?text=" + encodeURIComponent(message.join("\n")));
    }

    // Tableaux Tournage : un sélecteur 1, 2 ou 3 caméras plutôt que trois tableaux à la suite.
    var cameraSwitch = document.querySelector("[data-camera-switch]");
    if (cameraSwitch) {
        var cameraTables = document.querySelectorAll("[data-cameras-table]");
        var showCameras = function (count) {
            cameraTables.forEach(function (table) { table.hidden = table.getAttribute("data-cameras-table") !== count; });
            cameraSwitch.querySelectorAll("[data-cameras]").forEach(function (button) {
                var active = button.getAttribute("data-cameras") === count;
                button.classList.toggle("active", active);
                button.setAttribute("aria-pressed", active ? "true" : "false");
            });
        };
        cameraSwitch.hidden = false;
        document.querySelectorAll("[data-camera-title]").forEach(function (title) { title.hidden = true; });
        cameraSwitch.addEventListener("click", function (event) {
            var button = event.target.closest("[data-cameras]");
            if (button) showCameras(button.getAttribute("data-cameras"));
        });
        showCameras("1");
    }

    form.addEventListener("change", render);
    form.addEventListener("submit", function (event) { event.preventDefault(); });
    render();
})(typeof window !== "undefined" ? window : globalThis);
