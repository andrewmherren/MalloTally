# GitHub Copilot Instructions for MalloTally

## Code Style Guidelines

### CSS and JavaScript
- **NEVER** use inline styles (`<style>` tags) or inline scripts (`<script>` tags) in templates
- **ALWAYS** place CSS in separate files under `core/static/themes/[theme-name]/`
- **ALWAYS** place JavaScript in separate files under `core/static/js/`
- Link CSS files using: `<link rel="stylesheet" href="{% static 'themes/default/[file].css' %}">`
- Link JS files using: `<script src="{% static 'js/[file].js' %}"></script>`
- Keep inline `style=""` attributes to a minimum; prefer CSS classes

### Theme Structure
- All styling must support theming through the `core/static/themes/` structure
- Theme-specific CSS files belong in `core/static/themes/[theme-name]/`
- JavaScript files belong in `core/static/js/`
- Page-specific styles should be in dedicated CSS files (e.g., `login.css`, `inventory.css`)
- Global styles belong in `main.css`

### Django Permissions
- Use custom permissions defined in models: `inventory.can_view_inventory`, `inventory.can_edit_inventory`
- Check permissions in templates using: `{% if perms.app.permission_name %}`
- Check permissions in views using: `@permission_required("app.permission_name", raise_exception=True)`

### Modal Implementation
- **ALWAYS use custom modals** - Implement all modals using the custom `.modal-overlay` pattern (see `customer_detail.html` and `order_detail.html` for examples)
- **Custom Modal Pattern**:
  - HTML structure: `.modal-overlay` wrapper with `.modal` child
  - CSS: Overlay positioning, show/hide states with opacity transitions
  - JavaScript: Simple event listeners for show/hide/cancel
  - Better for consistency, fine-grained control, and avoiding external dependencies
- **Do NOT use Bootstrap modals** - Bootstrap modals add complexity and require ensuring Bootstrap JS is always loaded
- **Custom Modal Implementation Details**:
  - HTML: `<div class="modal-overlay" aria-hidden="true"><div class="modal">...</div></div>`
  - Toggle button: `id="[name]-toggle"` to target from JavaScript
  - Overlay click closes: Wire up click handler on modal-overlay element itself
  - Form submission closes: Automatically close after form processes
  - Cancel button class: `modal-cancel` for styling and automatic event handling
  - CSS: Use `.modal-overlay.show` class to control visibility, smooth transitions on opacity/visibility

### Iconography
- **Save**: `<i class="bi bi-save"></i>`
- **Delete**: `<i class="bi bi-trash"></i>`
- **Edit**: `<i class="bi bi-pencil"></i>`
- **Add**: `<i class="bi bi-plus-lg"></i>`
- **Cancel**: `<i class="bi bi-x-lg"></i>`
- **Audit Log**: `<i class="bi bi-journal-text"></i>`

### Button Styling Consistency
- **Small Icon Buttons** (for inline actions like edit/delete in cards and forms):
  - Class: `btn btn-sm btn-outline-secondary` (edit/cancel), `btn btn-sm btn-success` (save), `btn btn-sm btn-danger` (delete)
  - Size: `padding: 0.35rem 0.6rem; font-size: 0.8rem;`
  - Icons: Small size (`font-size: 0.9rem`) with 0.35rem gap from text
  - Used in: Contact cards, inline form actions, edit toggles
  - Example: `<button class="btn btn-sm btn-outline-secondary"><i class="bi bi-pencil"></i></button>`
  
- **Regular Buttons** (for page-level actions like submit/cancel):
  - Class: `btn btn-outline-secondary` (cancel/action), `btn btn-success` (save), `btn btn-danger` (delete)
  - Size: `padding: 0.6rem 1.2rem; font-size: 0.95rem;`
  - Icons: Regular size (`font-size: 1rem`) with 0.5rem gap from text
  - Used in: Form submissions, primary actions, large forms
  - Example: `<button class="btn btn-success"><i class="bi bi-save"></i> Save Changes</button>`

- **Color Scheme**:
  - `btn-outline-secondary`: Light gray background (#ecf0f1), dark text (#2c3e50), light border (#bdc3c7)
  - `btn-success`: Green background (#27ae60), white text
  - `btn-danger`: Red background (#c0392b), white text
  - Hover effects: Darker shade of background with shadow and slight upward transform

- **Audit Log buttons** (Order, Customer, Inventory): 
  - Class: `btn btn-outline-secondary` with Audit Log icon (`bi bi-journal-text`)
  - Size: Regular button size (full width action buttons)
  - Color: Light gray background (#ecf0f1) with dark text (#2c3e50)
  - Hover: Darker gray background (#d5dbdb) with darker border (#95a5a6)

### File Organization
- Templates: `[app]/templates/[app]/[template].html`
- CSS files: `core/static/themes/[theme-name]/[file].css`
- JavaScript files: `core/static/js/[file].js`
- Models: `[app]/models.py`
- Views: `[app]/views.py`
- Admin: `[app]/admin.py`

## Best Practices
- Always use `select_related()` for foreign key queries to optimize database access
- Validate data at the model level using `clean()` method
- Use meaningful class names that describe purpose, not appearance
- Keep templates DRY - extend base templates and use includes
- Add docstrings to bridge tables and complex models
