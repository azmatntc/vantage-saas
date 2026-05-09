/**
 * Vantage Embed SDK
 * Embed a Vantage dashboard into any web page via iframe + PostMessage API.
 *
 * Usage:
 *   <script src="https://app.vantage.io/sdk/embed.js"></script>
 *   <script>
 *     VantageSDK.init({
 *       embedToken: 'uuid-here',
 *       container: '#dashboard-container',
 *       theme: { primaryColor: '#4f46e5' }
 *     });
 *   </script>
 */
(function (window) {
  'use strict';

  const BASE_URL = window.VANTAGE_BASE_URL || 'https://app.vantage.io';

  window.VantageSDK = {
    _frames: {},

    init({ embedToken, container, theme = {} }) {
      const el = typeof container === 'string'
        ? document.querySelector(container)
        : container;

      if (!el) {
        console.error('[VantageSDK] Container not found:', container);
        return;
      }

      const iframe = document.createElement('iframe');
      iframe.src = `${BASE_URL}/embed/${embedToken}`;
      iframe.style.cssText = 'width:100%;height:100%;border:none;border-radius:8px;';
      iframe.setAttribute('title', 'Vantage Dashboard');
      iframe.setAttribute('allowfullscreen', '');
      iframe.setAttribute('loading', 'lazy');
      el.appendChild(iframe);

      this._frames[embedToken] = iframe;

      // Send initial theme once iframe is ready
      iframe.addEventListener('load', () => {
        this._post(embedToken, { type: 'init', theme });
      });

      // Listen for messages from iframe
      window.addEventListener('message', (event) => {
        if (event.source !== iframe.contentWindow) return;
        const { type, payload } = event.data || {};
        if (type === 'ready') {
          this._post(embedToken, { type: 'init', theme });
        }
        if (type === 'filter_changed') {
          el.dispatchEvent(new CustomEvent('vantage:filter_changed', { detail: payload, bubbles: true }));
        }
      });
    },

    setTheme(embedToken, theme) {
      this._post(embedToken, { type: 'theme', theme });
    },

    setFilters(embedToken, filters) {
      this._post(embedToken, { type: 'filters', filters });
    },

    _post(embedToken, data) {
      const frame = this._frames[embedToken];
      if (frame?.contentWindow) {
        frame.contentWindow.postMessage(data, BASE_URL);
      }
    },
  };
})(window);
