// Flodesk popup form. Shows on a visitor's first visit only, then loads the Flodesk script once.
// To test again, add ?popup=test to any page address.
(function () {
  var formId = '6b367e1362e753eb7f1a8a99';
  var key = 'kl_popup_seen';
  var testing = /[?&]popup=test\b/.test(window.location.search);
  try {
    if (!testing && window.localStorage.getItem(key)) return;
    window.localStorage.setItem(key, '1');
  } catch (e) {}
  if (!document.querySelector('script[src*="assets.flodesk.com"]')) {
    (function (w, d, t, h, s, n) {
      w.FlodeskObject = n;
      var fn = function () {
        (w[n].q = w[n].q || []).push(arguments);
      };
      w[n] = w[n] || fn;
      var f = d.getElementsByTagName(t)[0];
      var v = '?v=' + Math.floor(new Date().getTime() / (120 * 1000)) * 60;
      var sm = d.createElement(t);
      sm.async = true;
      sm.type = 'module';
      sm.src = h + s + '.mjs' + v;
      f.parentNode.insertBefore(sm, f);
      var sn = d.createElement(t);
      sn.async = true;
      sn.noModule = true;
      sn.src = h + s + '.js' + v;
      f.parentNode.insertBefore(sn, f);
    })(window, document, 'script', 'https://assets.flodesk.com', '/universal', 'fd');
  }
  if (window.fd) window.fd('form', { formId: formId });
})();
