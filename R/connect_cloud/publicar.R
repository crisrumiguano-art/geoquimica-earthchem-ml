# Publica (o actualiza) en Posit Connect Cloud las copias de docs/rpubs/*.html, cuenta rosemeri.
# Uso, desde la raíz del repo: Rscript R/connect_cloud/publicar.R [archivo1 archivo2 ...]
# Cada documento tiene su carpeta R/connect_cloud/<nombre>/ con el registro de rsconnect (rsconnect/*.dcf):
# así una nueva corrida actualiza el mismo contenido, con la misma dirección. Escribe docs/data/connect_cloud.json.
args <- commandArgs(TRUE)
html <- list.files("docs/rpubs", pattern = "^(0[1-9]|inf|reg)_.*\\.html$")
if (length(args)) html <- intersect(html, args)
json <- "docs/data/connect_cloud.json"
res <- if (file.exists(json)) jsonlite::fromJSON(json, simplifyVector = FALSE) else list()
for (a in html) {
  nombre <- sub("\\.html$", "", a)
  slug <- if (grepl("^0", nombre)) paste0("desc-", gsub("_", "-", nombre)) else gsub("_", "-", nombre)
  dir <- file.path("R/connect_cloud", nombre)
  dir.create(dir, showWarnings = FALSE)
  file.copy(file.path("docs/rpubs", a), file.path(dir, "index.html"), overwrite = TRUE)
  h <- readLines(file.path(dir, "index.html"), encoding = "UTF-8", warn = FALSE)
  titulo <- sub(".*<title>(.*)</title>.*", "\\1", grep("<title>", h, value = TRUE)[1])
  ok <- tryCatch({
    rsconnect::deployApp(appDir = dir, appFiles = "index.html", appPrimaryDoc = "index.html",
                         appName = tolower(slug), appTitle = titulo, account = "rosemeri",
                         server = "connect.posit.cloud", launch.browser = FALSE, forceUpdate = TRUE,
                         logLevel = "quiet")
    TRUE
  }, error = function(e) { message(a, ": ", conditionMessage(e)); FALSE })
  if (!ok) next
  d <- rsconnect::deployments(dir)
  id <- d$appId[nrow(d)]
  res[[nombre]] <- list(titulo = titulo, rpubs = paste0("https://rpubs.com/rosemeri/", slug),
                        connect = paste0("https://", id, ".share.connect.posit.cloud/"))
  cat(nombre, "->", res[[nombre]]$connect, "\n")
}
jsonlite::write_json(res, json, auto_unbox = TRUE, pretty = TRUE)
