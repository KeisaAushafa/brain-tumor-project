
document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.getElementById("sidebar");
    const mobileMenu = document.getElementById("mobileMenu");

    const navLinks = Array.from(
        document.querySelectorAll(".nav-link")
    );

    const sections = Array.from(
        document.querySelectorAll(".content-section")
    );

    const galleryGrid = document.getElementById("galleryGrid");
    const galleryStatus = document.getElementById("galleryStatus");
    const galleryEmpty = document.getElementById("galleryEmpty");
    const galleryPagination = document.getElementById("galleryPagination");
    const galleryFilters = Array.from(
        document.querySelectorAll(".gallery-filter")
    );
    const galleryShortcuts = Array.from(
        document.querySelectorAll("[data-gallery-shortcut]")
    );
    const galleryImages = Array.isArray(window.brainTumorGallery)
        ? window.brainTumorGallery
        : [];
    const galleryPageSize = 48;
    let activeGalleryCategory = "all";
    let activeGalleryPage = 1;

    function setActiveLink(id) {
        navLinks.forEach(function (link) {
            const target = link.getAttribute("href");

            link.classList.toggle(
                "active",
                target === "#" + id
            );
        });

        sections.forEach(function (section) {
            section.classList.toggle(
                "active-view",
                section.id === id
            );
        });
    }

    // Klik menu navigasi.
    navLinks.forEach(function (link) {
        link.addEventListener("click", function () {
            if (this.getAttribute("href").startsWith("predict.php")) {
                return;
            }

            const id = this.getAttribute("href").replace("#", "");

            setActiveLink(id);

            if (sidebar) {
                sidebar.classList.remove("open");
            }
        });
    });

    // Membaca hash saat halaman dibuka.
    function activateFromHash() {
        const id = window.location.hash.replace("#", "");

        setActiveLink(
            id && document.getElementById(id)
                ? id
                : "dashboard"
        );
    }

    activateFromHash();

    window.addEventListener("hashchange", activateFromHash);

    function filteredGalleryImages() {
        return activeGalleryCategory === "all"
            ? galleryImages
            : galleryImages.filter(function (image) {
                return image.label === activeGalleryCategory;
            });
    }

    function renderGallery(reset) {
        if (!galleryGrid) {
            return;
        }

        const filteredImages = filteredGalleryImages();

        if (reset) {
            activeGalleryPage = 1;
            galleryGrid.replaceChildren();
        }

        const totalPages = Math.ceil(filteredImages.length / galleryPageSize);
        const startIndex = (activeGalleryPage - 1) * galleryPageSize;
        const endIndex = Math.min(startIndex + galleryPageSize, filteredImages.length);
        galleryGrid.replaceChildren();

        for (let index = startIndex; index < endIndex; index++) {
            const image = filteredImages[index];
            const card = document.createElement("a");
            const preview = document.createElement("img");
            const label = document.createElement("span");

            card.className = "gallery-image-card";
            card.href = image.src;
            card.target = "_blank";
            card.rel = "noopener";
            card.setAttribute("aria-label", "Buka citra MRI " + image.label);

            preview.src = image.src;
            preview.alt = "Citra MRI " + image.label;
            preview.loading = "lazy";
            preview.decoding = "async";
            preview.addEventListener("error", function () {
                card.classList.add("image-error");
                preview.alt = "Gambar MRI tidak dapat dimuat";
            });

            label.className = "gallery-image-label";
            label.textContent = image.label.replace(/^\w/, function (first) {
                return first.toUpperCase();
            });

            card.append(preview, label);
            galleryGrid.appendChild(card);
        }

        galleryStatus.textContent = filteredImages.length
            ? "Menampilkan " + (startIndex + 1) + "–" + endIndex + " dari "
                + filteredImages.length + " gambar · Halaman "
                + activeGalleryPage + " dari " + totalPages
            : "Gambar untuk kategori ini belum tersedia.";
        galleryEmpty.hidden = filteredImages.length > 0;
        renderGalleryPagination(totalPages);
    }

    function renderGalleryPagination(totalPages) {
        if (!galleryPagination) {
            return;
        }

        galleryPagination.replaceChildren();
        galleryPagination.hidden = totalPages <= 1;

        if (totalPages <= 1) {
            return;
        }

        function addButton(label, page, options) {
            const button = document.createElement("button");
            button.type = "button";
            button.className = "gallery-page-button";
            button.textContent = label;
            button.disabled = Boolean(options.disabled);
            button.setAttribute("aria-label", options.ariaLabel);

            if (options.current) {
                button.classList.add("active");
                button.setAttribute("aria-current", "page");
            }

            button.addEventListener("click", function () {
                activeGalleryPage = page;
                renderGallery(false);
            });

            galleryPagination.appendChild(button);
        }

        function addEllipsis() {
            const ellipsis = document.createElement("span");
            ellipsis.className = "gallery-page-ellipsis";
            ellipsis.textContent = "…";
            galleryPagination.appendChild(ellipsis);
        }

        addButton("‹", Math.max(1, activeGalleryPage - 1), {
            disabled: activeGalleryPage === 1,
            ariaLabel: "Halaman sebelumnya"
        });

        const pages = new Set([1, totalPages]);
        for (
            let page = Math.max(1, activeGalleryPage - 1);
            page <= Math.min(totalPages, activeGalleryPage + 1);
            page++
        ) {
            pages.add(page);
        }

        if (activeGalleryPage <= 3) {
            pages.add(2);
            pages.add(3);
        }
        if (activeGalleryPage >= totalPages - 2) {
            pages.add(totalPages - 1);
            pages.add(totalPages - 2);
        }

        const orderedPages = Array.from(pages)
            .filter(function (page) {
                return page >= 1 && page <= totalPages;
            })
            .sort(function (first, second) {
                return first - second;
            });

        let previousPage = 0;
        orderedPages.forEach(function (page) {
            if (previousPage && page - previousPage > 1) {
                addEllipsis();
            }

            addButton(String(page), page, {
                current: page === activeGalleryPage,
                ariaLabel: "Halaman " + page
            });
            previousPage = page;
        });

        addButton("›", Math.min(totalPages, activeGalleryPage + 1), {
            disabled: activeGalleryPage === totalPages,
            ariaLabel: "Halaman berikutnya"
        });
    }

    galleryFilters.forEach(function (filter) {
        filter.addEventListener("click", function () {
            activeGalleryCategory = this.dataset.galleryCategory || "all";

            galleryFilters.forEach(function (item) {
                item.classList.toggle("active", item === filter);
            });

            renderGallery(true);
        });
    });

    galleryShortcuts.forEach(function (shortcut) {
        shortcut.addEventListener("click", function () {
            activeGalleryCategory = this.dataset.galleryShortcut || "all";

            galleryFilters.forEach(function (filter) {
                filter.classList.toggle(
                    "active",
                    filter.dataset.galleryCategory === activeGalleryCategory
                );
            });

            setActiveLink("galeri");
            renderGallery(true);
        });
    });

    renderGallery(true);

    // Tombol menu untuk tampilan HP.
    if (mobileMenu && sidebar) {

        mobileMenu.addEventListener("click", function () {
            sidebar.classList.toggle("open");
        });

        document.addEventListener("click", function (event) {

            const clickedInsideSidebar =
                sidebar.contains(event.target);

            const clickedMenu =
                mobileMenu.contains(event.target);

            if (!clickedInsideSidebar && !clickedMenu) {
                sidebar.classList.remove("open");
            }

        });
    }

    // Menangani gambar yang gagal dimuat.
    document.querySelectorAll("img").forEach(function (img) {

        img.addEventListener("error", function () {
            this.classList.add("image-error");
            this.alt = "Gambar tidak dapat dimuat. Periksa lokasi file.";
        });

    });

});
