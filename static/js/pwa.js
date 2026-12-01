
// Register FoodWise Service Worker

if ("serviceWorker" in navigator) {

    window.addEventListener("load", function () {

        navigator.serviceWorker
            .register("/service-worker.js")
            .then(function (registration) {

                console.log(
                    "FoodWise Service Worker registered successfully:",
                    registration.scope
                );

            })
            .catch(function (error) {

                console.log(
                    "Service Worker registration failed:",
                    error
                );

            });

    });

}
