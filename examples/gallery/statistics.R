#!/usr/bin/env Rscript
# Paired observations from R's public datasets::sleep example.
# Source: https://stat.ethz.ch/R-manual/R-patched/library/datasets/html/sleep.html
# Each ID identifies the same person under both drug conditions. No hypothesis
# test, fitted model, summary estimate, or significance annotation is computed.
# Usage: Rscript statistics.R --outdir ./gallery-r
# Requires existing ggplot2, svglite, ragg and jsonlite packages; installs nothing.

main <- function() {
  args <- commandArgs(trailingOnly = TRUE)
  usage <- "Usage: Rscript statistics.R --outdir PATH"
  if (identical(args, "--help")) {
    cat(usage, "\n")
    return(invisible(NULL))
  }
  if (length(args) != 2L || args[[1L]] != "--outdir" || !nzchar(args[[2L]])) {
    stop(usage, call. = FALSE)
  }
  script_arg <- commandArgs(trailingOnly = FALSE)
  script_arg <- script_arg[startsWith(script_arg, "--file=")]
  if (length(script_arg) != 1L) {
    stop("Run this example with Rscript so its data path is unambiguous.", call. = FALSE)
  }
  script_file <- normalizePath(sub("^--file=", "", script_arg), mustWork = TRUE)
  csv_file <- file.path(dirname(script_file), "data", "sleep.csv")

  packages <- c("ggplot2", "svglite", "ragg", "jsonlite")
  missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)]
  if (length(missing)) {
    stop("This example needs existing packages: ", paste(missing, collapse = ", "),
         ". No packages were installed.", call. = FALSE)
  }
  if (!isTRUE(capabilities("cairo"))) {
    stop("A Cairo-enabled R runtime is required for the PDF text export.", call. = FALSE)
  }
  font_family <- "DejaVu Sans"
  available_fonts <- systemfonts::system_fonts()
  if (!any(available_fonts$family == font_family)) {
    stop("DejaVu Sans must already be available to the graphics devices.", call. = FALSE)
  }

  observations <- utils::read.csv(
    csv_file, colClasses = c(extra = "numeric", group = "character", ID = "character"),
    stringsAsFactors = FALSE, check.names = FALSE
  )
  if (!identical(names(observations), c("extra", "group", "ID"))) {
    stop("sleep.csv must have exactly the columns extra, group, ID.", call. = FALSE)
  }
  if (anyNA(observations) || !all(is.finite(observations$extra)) ||
      !setequal(observations$group, c("1", "2")) ||
      !setequal(observations$ID, as.character(seq_len(10L)))) {
    stop("Expected finite observations for IDs 1-10 and conditions 1 and 2.", call. = FALSE)
  }
  if (anyDuplicated(observations[c("ID", "group")])) {
    stop("Each ID must have exactly one observation per condition.", call. = FALSE)
  }
  pair_counts <- table(
    factor(observations$ID, levels = as.character(seq_len(10L))),
    factor(observations$group, levels = c("1", "2"))
  )
  if (nrow(observations) != 20L || !all(pair_counts == 1L)) {
    stop("All 10 IDs must have one observation under each of the two conditions.", call. = FALSE)
  }

  canonical <- function(x) {
    x <- data.frame(extra = as.numeric(x$extra), group = as.character(x$group),
                    ID = as.character(x$ID), stringsAsFactors = FALSE)
    x <- x[order(as.integer(x$ID), as.integer(x$group)), , drop = FALSE]
    rownames(x) <- NULL
    x
  }
  observations <- canonical(observations)
  source_matches <- identical(observations, canonical(datasets::sleep))
  if (!source_matches) {
    stop("The bundled CSV differs from datasets::sleep; refusing a misleading source claim.",
         call. = FALSE)
  }

  ids <- as.character(seq_len(10L))
  first <- observations[observations$group == "1", , drop = FALSE]
  second <- observations[observations$group == "2", , drop = FALSE]
  paired_values <- data.frame(
    ID = ids,
    condition_1_extra = first$extra[match(ids, first$ID)],
    condition_2_extra = second$extra[match(ids, second$ID)],
    stringsAsFactors = FALSE
  )
  observations$subject <- factor(observations$ID, levels = ids)
  observations$condition <- factor(observations$group, levels = c("1", "2"),
                                    labels = c("Drug 1", "Drug 2"))
  # Fixed display offsets spread the nearby Drug 1 values for IDs 3, 5 and 9.
  # Each subject keeps the SAME offset under both drugs. No y value is changed.
  offset_by_id <- stats::setNames(
    seq(-0.035, 0.035, length.out = 10L),
    c("3", "2", "1", "4", "5", "6", "7", "8", "9", "10")
  )
  observations$display_x <- as.numeric(observations$condition) +
    unname(offset_by_id[observations$ID])
  colors <- c("Drug 1" = "#57768D", "Drug 2" = "#B47C72")

  plot <- ggplot2::ggplot(observations, ggplot2::aes(x = display_x, y = extra)) +
    ggplot2::geom_hline(yintercept = 0, colour = "#D7D7D7", linewidth = 0.3) +
    ggplot2::geom_line(ggplot2::aes(group = subject), colour = "#ADADAD", linewidth = 0.35) +
    ggplot2::geom_point(ggplot2::aes(colour = condition), size = 2.2) +
    ggplot2::scale_colour_manual(values = colors, guide = "none") +
    ggplot2::scale_x_continuous(breaks = c(1, 2), labels = c("Drug 1", "Drug 2"),
                              expand = ggplot2::expansion(mult = 0)) +
    ggplot2::scale_y_continuous(breaks = seq(-2, 6, 2),
                              expand = ggplot2::expansion(mult = 0)) +
    ggplot2::coord_cartesian(xlim = c(0.55, 2.45), ylim = c(-2, 6)) +
    ggplot2::labs(x = NULL, y = "Extra sleep relative to control (h)") +
    ggplot2::theme_classic(base_size = 9, base_family = font_family) +
    ggplot2::theme(
      axis.line = ggplot2::element_line(colour = "#595959", linewidth = 0.3),
      axis.ticks = ggplot2::element_line(colour = "#595959", linewidth = 0.3),
      axis.text = ggplot2::element_text(colour = "#303030"),
      axis.text.x = ggplot2::element_text(margin = ggplot2::margin(t = 5)),
      axis.title.y = ggplot2::element_text(margin = ggplot2::margin(r = 8)),
      panel.background = ggplot2::element_rect(fill = "white", colour = NA),
      plot.background = ggplot2::element_rect(fill = "white", colour = NA),
      plot.margin = ggplot2::margin(9, 12, 9, 9)
    )

  # Verify the actual geometry: 20 unchanged points and 10 complete paired lines.
  geometry <- ggplot2::ggplot_build(plot)$data
  lines <- geometry[[2L]]
  points <- geometry[[3L]]
  points_match <- nrow(points) == 20L &&
    identical(points$y, observations$extra) &&
    identical(as.numeric(points$x), observations$display_x)
  lines_match <- nrow(lines) == 20L && length(unique(lines$group)) == 10L &&
    all(vapply(seq_len(10L), function(i) {
      values <- lines[lines$group == i, , drop = FALSE]
      values <- values[order(values$x), , drop = FALSE]
      identical(as.numeric(values$x), c(1, 2) + offset_by_id[[ids[[i]]]]) &&
        identical(values$y, c(paired_values$condition_1_extra[[i]],
                              paired_values$condition_2_extra[[i]]))
    }, logical(1)))
  if (!points_match || !lines_match) {
    stop("The plotted geometry does not retain every original paired observation.", call. = FALSE)
  }

  outdir <- path.expand(args[[2L]])
  if (dir.exists(outdir) && length(list.files(outdir, all.files = TRUE, no.. = TRUE))) {
    stop("Use a fresh output directory; existing example artifacts are not overwritten.", call. = FALSE)
  }
  if (!dir.exists(outdir) && !dir.create(outdir, recursive = TRUE)) {
    stop("Could not create output directory: ", outdir, call. = FALSE)
  }
  outdir <- normalizePath(outdir, mustWork = TRUE)
  width_mm <- 160
  height_mm <- 100
  width_in <- width_mm / 25.4
  height_in <- height_mm / 25.4
  dpi <- 190.5 # Exactly 1200 x 750 pixels at 160 x 100 mm.
  outputs <- file.path(outdir, c("statistics.svg", "statistics.pdf", "statistics.png"))
  draw <- function(open_device) {
    open_device()
    on.exit(grDevices::dev.off(), add = TRUE)
    print(plot)
  }
  draw(function() svglite::svglite(outputs[[1L]], width = width_in, height = height_in,
                                  bg = "white", system_fonts = list(sans = font_family)))
  draw(function() grDevices::cairo_pdf(outputs[[2L]], width = width_in, height = height_in,
                                      family = font_family, bg = "white", onefile = TRUE))
  draw(function() ragg::agg_png(outputs[[3L]], width = width_mm, height = height_mm,
                               units = "mm", res = dpi, background = "white"))
  utils::write.csv(paired_values, file.path(outdir, "paired-values.csv"), row.names = FALSE)
  audit <- list(
    example = "Paired observations: datasets::sleep",
    source = list(
      dataset = "datasets::sleep",
      documentation = "https://stat.ethz.ch/R-manual/R-patched/library/datasets/html/sleep.html",
      original_reference = "Cushny and Peebles (1905), Journal of Physiology 32, 501-510",
      R_version = R.version.string,
      datasets_version = as.character(utils::packageVersion("datasets")),
      bundled_csv = "data/sleep.csv",
      csv_md5 = unname(tools::md5sum(csv_file)),
      exact_match_to_installed_dataset = source_matches
    ),
    observations = list(rows = nrow(observations), subjects = 10L, conditions = 2L,
                         complete_pairs = nrow(paired_values), duplicate_id_condition = 0L,
                         missing_or_nonfinite_values = 0L, unit = "hours relative to control"),
    drawing = list(points = nrow(points), paired_lines = length(unique(lines$group)),
                   points_match_source = points_match, paired_lines_match_values = lines_match,
                   raw_points_shown = TRUE, inferential_tests_performed = FALSE,
                   significance_annotations = FALSE, font_family = font_family,
                   condition_colors = as.list(colors),
                   horizontal_offset = list(
                     purpose = "Display separation only; original y values are unchanged",
                     method = "Fixed per-ID offsets, identical under both drugs; no random jitter",
                     unit = "Drug spacing (Drug 1 at x=1; Drug 2 at x=2)",
                     range = c(-0.035, 0.035), per_ID = as.list(offset_by_id),
                     same_offset_under_both_drugs = TRUE,
                     changes_input_data_or_inference = FALSE
                   ), width_mm = width_mm,
                   height_mm = height_mm, png_width_px = 1200L, png_height_px = 750L,
                   png_dpi = dpi, background = "white", inside_title = FALSE),
    packages = as.list(setNames(vapply(packages, function(p) {
      as.character(utils::packageVersion(p))
    }, character(1)), packages)),
    exports = list(svg = "statistics.svg", pdf = "statistics.pdf", png = "statistics.png",
                   paired_values = "paired-values.csv")
  )
  jsonlite::write_json(audit, file.path(outdir, "paired-audit.json"),
                       auto_unbox = TRUE, pretty = TRUE, digits = NA)
  cat("Wrote paired observations to ", outdir, "\n",
      "10 complete pairs; 20 unchanged raw points; no inferential tests.\n", sep = "")
  invisible(NULL)
}

tryCatch(main(), error = function(e) {
  message("statistics.R: ", conditionMessage(e))
  quit(status = 1L)
})
