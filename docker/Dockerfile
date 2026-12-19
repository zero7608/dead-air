FROM nginx:stable-alpine
# Pick up Alpine security fixes released after the base image was built
RUN apk upgrade --no-cache
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY src/ /usr/share/nginx/html/
COPY ATTRIBUTION.md /usr/share/nginx/html/ATTRIBUTION.md
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1/ >/dev/null || exit 1
