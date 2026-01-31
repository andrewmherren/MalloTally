/* Theme Configuration - Default Theme
 * 
 * This file documents the structure for creating additional themes.
 * 
 * THEME STRUCTURE:
 * ===============
 * core/static/themes/
 *   ├── default/              (Current theme)
 *   │   ├── main.css          (Global styles)
 *   │   ├── login.css         (Login page styles)
 *   │   └── [page].css        (Page-specific styles)
 *   │
 *   └── [new-theme]/          (Example: 'dark', 'light', 'corporate', etc.)
 *       ├── main.css          (Global styles)
 *       ├── login.css         (Login page styles)
 *       └── [page].css        (Page-specific styles)
 *
 * SWITCHING THEMES:
 * =================
 * 1. Update base.html: Change the static path from 'themes/default/main.css'
 *    to 'themes/[theme-name]/main.css'
 * 
 * 2. Update page-specific template blocks: Change the extra_head block
 *    to link the appropriate theme CSS files
 *
 * TEMPLATE PATTERN:
 * =================
 * {% block extra_head %}
 * <link rel="stylesheet" href="{% static 'themes/default/login.css' %}">
 * {% endblock %}
 *
 * COLOR VARIABLES FOR DEFAULT THEME:
 * ==================================
 * Primary Gradient: #667eea to #764ba2
 * Primary Dark: #2c3e50
 * Primary Medium: #34495e
 * Accent: #3498db
 * Accent Dark: #2980b9
 * Background Light: #f5f5f5
 * Background White: #fff
 * Error: #721c24
 * Error Light: #f8d7da
 * Success: #155724
 * Success Light: #d4edda
 * Warning: #856404
 * Warning Light: #fff3cd
 * Border: #e0e0e0
 * Border Light: #ecf0f1
 */
