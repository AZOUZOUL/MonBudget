document.addEventListener("DOMContentLoaded", function () {

    const bouton = document.getElementById("boutonWhatsApp");
    const champMessage = document.getElementById("messageDeveloppeur");

    // Vérifier que les éléments existent sur la page
    if (!bouton || !champMessage) return;

    bouton.addEventListener("click", function () {

        const message = champMessage.value.trim();

        if (!message) {
            alert("Veuillez écrire votre message avant de l'envoyer.");
            champMessage.focus();
            return;
        }

        // Numéro WhatsApp du développeur
        // Remplacer ce numéro par le véritable numéro plus tard.
        const numeroDeveloppeur = "22654913706";

        const nomUtilisateur = document.getElementById("nomUtilisateur").value;

        const texte =
            "Bonjour, je vous contacte depuis MonBudget.\n\n" +
            "Utilisateur : " + nomUtilisateur + "\n\n" +
            "Mon message :\n" + message;

        const url = "https://wa.me/" + numeroDeveloppeur +
                    "?text=" + encodeURIComponent(texte);

        window.open(url, "_blank");

    });

});