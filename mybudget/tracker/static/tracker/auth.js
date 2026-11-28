document.addEventListener("DOMContentLoaded", function () {

    const boutons = document.querySelectorAll(".auth-toggle-password");

    boutons.forEach(function (bouton) {

        bouton.addEventListener("click", function () {

            const conteneur = bouton.closest(".auth-password-wrapper");
            const champ = conteneur.querySelector("input");

            if (champ.type === "password") {
                champ.type = "text";
                bouton.textContent = "🙈";
                bouton.setAttribute("aria-label", "Masquer le mot de passe");
                bouton.setAttribute("aria-pressed", "true");

            } else {
                champ.type = "password";
                bouton.textContent = "👁";
                bouton.setAttribute("aria-label", "Afficher le mot de passe");
                bouton.setAttribute("aria-pressed", "false");
            }

        });

    });

});