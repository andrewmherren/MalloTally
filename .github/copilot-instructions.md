# GitHub Copilot Instructions for MalloTally

## Code Style Guidelines

### CSS and JavaScript
- **NEVER** use inline styles (`<style>` tags) or inline scripts (`<script>` tags) in templates
- **ALWAYS** place CSS in separate files under `core/static/themes/[theme-name]/`
- **ALWAYS** place JavaScript in separate files under `core/static/themes/[theme-name]/`
- Link CSS files using: `<link rel="stylesheet" href="{% static 'themes/default/[file].css' %}">`
- Link JS files using: `<script src="{% static 'themes/default/[file].js' %}"></script>`
- Keep inline `style=""` attributes to a minimum; prefer CSS classes

### Theme Structure
- All styling must support theming through the `core/static/themes/` structure
- Theme-specific files belong in `core/static/themes/[theme-name]/`
- Page-specific styles should be in dedicated CSS files (e.g., `login.css`, `inventory.css`)
- Global styles belong in `main.css`

### Django Permissions
- Use custom permissions defined in models: `inventory.can_view_inventory`, `inventory.can_edit_inventory`
- Check permissions in templates using: `{% if perms.app.permission_name %}`
- Check permissions in views using: `@permission_required("app.permission_name", raise_exception=True)`

### File Organization
- Templates: `[app]/templates/[app]/[template].html`
- Static files: `core/static/themes/[theme-name]/[file].[ext]`
- Models: `[app]/models.py`
- Views: `[app]/views.py`
- Admin: `[app]/admin.py`

## Best Practices
- Always use `select_related()` for foreign key queries to optimize database access
- Validate data at the model level using `clean()` method
- Use meaningful class names that describe purpose, not appearance
- Keep templates DRY - extend base templates and use includes
- Add docstrings to bridge tables and complex models
