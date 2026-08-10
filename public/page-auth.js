import { getCurrentUserProfile, requireAuth } from './auth.js';

// Internal pages include this module. Public landing and login pages do not.
requireAuth().catch(() => {
  window.location.replace('login.html');
});

function addNavigationItem(menu, href, icon, label, id = '') {
  if (menu.querySelector(`a[href="${href}"]`)) return;
  const link = document.createElement('a');
  link.href = href;
  link.className = 'menu-item';
  if (id) link.id = id;
  link.innerHTML = `<i class="fa-solid ${icon}"></i> ${label}`;
  menu.appendChild(link);
}

document.addEventListener('DOMContentLoaded', async () => {
  const menu = document.querySelector('.sidebar-menu');
  if (!menu) return;
  addNavigationItem(menu, 'theme-generator.html', 'fa-palette', 'Theme Visualizer');
  addNavigationItem(menu, 'compliance-agent.html', 'fa-clipboard-check', 'Compliance Agent');
  addNavigationItem(menu, 'insurance-agent.html', 'fa-shield-halved', 'Insurance Agent');
  try {
    const profile = await getCurrentUserProfile();
    if (profile?.is_admin) addNavigationItem(menu, 'admin-dashboard.html', 'fa-user-shield', 'Admin Dashboard');
  } catch (_) {
    // Authentication redirection is handled above; optional admin navigation can fail closed.
  }
});