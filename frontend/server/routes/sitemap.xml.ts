export default defineEventHandler((event) => {
  setHeader(event, "content-type", "application/xml");
  const base = String(useRuntimeConfig(event).public.siteUrl || "http://localhost:3000").replace(/\/$/, "");
  const pages = ["/", "/product", "/about", "/articles", "/wholesale", "/export", "/contact", "/support"];
  const langs = ["fa", "en", "ar", "tr"];
  const urls = langs.flatMap((lang) =>
    pages.map((page) => {
      const loc = lang === "fa" ? `${base}${page}` : `${base}/${lang}${page === "/" ? "" : page}`;
      return `<url><loc>${loc}</loc></url>`;
    })
  );
  return `<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls.join("")}</urlset>`;
});
