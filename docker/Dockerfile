FROM nginx:1.27-alpine
COPY src/ /usr/share/nginx/html/
COPY ATTRIBUTION.md /usr/share/nginx/html/ATTRIBUTION.md
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://localhost/ >/dev/null || exit 1