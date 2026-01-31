/* Accordion functionality */

document.addEventListener('DOMContentLoaded', function () {
    const accordionHeaders = document.querySelectorAll('.accordion-header');

    accordionHeaders.forEach(header => {
        header.addEventListener('click', function () {
            const content = this.nextElementSibling;
            const isOpen = content.classList.contains('show');

            // Close all other accordions
            document.querySelectorAll('.accordion-content.show').forEach(openContent => {
                openContent.classList.remove('show');
                openContent.previousElementSibling.setAttribute('aria-expanded', 'false');
            });

            // Toggle current accordion
            if (!isOpen) {
                content.classList.add('show');
                this.setAttribute('aria-expanded', 'true');
            } else {
                content.classList.remove('show');
                this.setAttribute('aria-expanded', 'false');
            }
        });

        // Set initial state
        header.setAttribute('aria-expanded', 'false');
    });
});
