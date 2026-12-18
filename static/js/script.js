// SmartTour Dashboard JavaScript

document.addEventListener("DOMContentLoaded", function () {

    // Sidebar active menu
    const menuItems = document.querySelectorAll(".sidebar a");

    menuItems.forEach(item => {
        item.addEventListener("click", function () {

            menuItems.forEach(link => {
                link.classList.remove("active");
            });

            this.classList.add("active");
        });
    });

    // Search functionality
    const searchButton = document.querySelector(".search-box button");
    const searchInput = document.querySelector(".search-box input");

    searchButton.addEventListener("click", function () {

        const searchValue = searchInput.value.trim();

        if (searchValue === "") {
            alert("Please enter a place or facility to search!");
        } else {
            alert("Searching for: " + searchValue);
        }

    });

});