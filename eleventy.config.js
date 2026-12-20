// Builds the site from the data files in src/_data. Run: npx @11ty/eleventy
module.exports = function (cfg) {
  cfg.addPassthroughCopy({ "src/images": "images", "src/css": "css", "src/js": "js", "src/admin": "admin" });
  const esc = s => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  // Fill {booking} / {instagram} shortcuts with the links in site settings
  const link = (u, site) => String(u ?? "").replace("{booking}", site.booking_link).replace("{instagram}", site.instagram);
  cfg.addFilter("link", link);
  // Images: control panel saves "/images/x.jpg"; pages sit at the root, so make it relative
  cfg.addFilter("img", u => String(u ?? "").replace(/^\//, ""));
  // Light text formatting: *italic*, [text](link), blank line = new paragraph
  const inline = s => esc(s).replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a href="$2">$1</a>').replace(/\*([^*]+)\*/g, "<em>$1</em>");
  cfg.addFilter("md", s => inline(s));
  cfg.addFilter("paras", s => String(s ?? "").split(/\n\s*\n/).map(p => "<p>" + inline(p.trim()) + "</p>").join(""));
  cfg.addFilter("slug", s => String(s ?? "").toLowerCase().replace(/[^a-z0-9]+/g, "-"));
  cfg.addFilter("fontParam", f => String(f).replace(/ /g, "+"));
  cfg.addFilter("shown", list => (list || []).filter(x => x.show !== false));
  return { dir: { input: "src", includes: "_includes", output: "_site" }, templateFormats: ["njk"], htmlTemplateEngine: "njk" };
};
