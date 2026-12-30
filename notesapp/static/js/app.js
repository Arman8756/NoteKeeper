/**
 * NoteKeeper — Custom JavaScript
 * Handles: mobile sidebar toggle, auto-dismiss alerts
 */

document.addEventListener('DOMContentLoaded', function () {

  // ----------------------------------------------------------------
  // Mobile sidebar toggle
  // ----------------------------------------------------------------
  const toggleBtn = document.getElementById('sidebarToggle');
  const sidebar   = document.getElementById('sidebar');

  if (toggleBtn && sidebar) {
    // Create overlay element for closing sidebar on tap-outside
    const overlay = document.createElement('div');
    overlay.classList.add('sidebar-overlay');
    document.body.appendChild(overlay);

    function openSidebar() {
      sidebar.classList.add('show');
      overlay.classList.add('show');
      document.body.style.overflow = 'hidden';
    }

    function closeSidebar() {
      sidebar.classList.remove('show');
      overlay.classList.remove('show');
      document.body.style.overflow = '';
    }

    toggleBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      if (sidebar.classList.contains('show')) {
        closeSidebar();
      } else {
        openSidebar();
      }
    });

    overlay.addEventListener('click', closeSidebar);
  }

  // ----------------------------------------------------------------
  // Auto-dismiss alert messages after 4 seconds
  // ----------------------------------------------------------------
  const alerts = document.querySelectorAll('.alert.alert-dismissible');
  alerts.forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = window.bootstrap && bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // ----------------------------------------------------------------
  // Confirm delete via inline data attribute (optional enhancement)
  // ----------------------------------------------------------------
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(el.dataset.confirm)) {
        e.preventDefault();
      }
    });
  });

});
