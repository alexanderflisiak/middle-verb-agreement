# Figures of paper 2, built only from committed result files (no model runs).
# Usage, from any directory:  Rscript papers/llm-agreement/figures/make_figures.R
suppressPackageStartupMessages(library(ggplot2))
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))

f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
HERE <- dirname(normalizePath(f[1]))
ROOT <- dirname(HERE)
read <- function(path) read.csv(file.path(ROOT, path))

cells <- read("mainstudy/results/cells.csv")
contrasts <- read("mainstudy/results/contrasts.csv")
gates <- read("mainstudy/results/gates.csv")
present <- read("tense_words/results/primary.csv")
sentences <- read.csv(gzfile(file.path(ROOT, "mainstudy/data/sentences.csv.gz")))

# Model order: passing models by parameter count, then the two that fail a gate.
MODELS <- c(gpt2 = "GPT-2", pythia410 = "Pythia-410M", qwen1.5b = "Qwen2.5-1.5B",
            gpt2xl = "GPT-2 XL", pythia2.8b = "Pythia-2.8B", smollm3 = "SmolLM3-3B",
            olmo1b = "OLMo-2-1B", qwen3b = "Qwen2.5-3B")
FAILS <- gates$model[gates$gate != "True"]
stopifnot(setequal(FAILS, c("olmo1b", "qwen3b")))
GROUPS <- c("Pass the checks", "Fail a check")
group <- function(m) factor(ifelse(m %in% FAILS, GROUPS[2], GROUPS[1]), GROUPS)
model_f <- function(m) factor(MODELS[m], rev(unname(MODELS)))

INK <- "#191919"; MUTED <- "#5c5c5c"; GRID <- "#e6e6e6"
BLUE <- "#257de0"; ORANGE <- "#f47230"; AQUA <- "#00b894"
# The arXiv layout draws the same figures narrower (so that text comes out larger in the paper), in
# the paper's font: FIG_WIDTH=6.5 FIG_FONT="TeX Gyre Termes" FIG_OUT=arxiv Rscript make_figures.R
WIDTH <- as.numeric(Sys.getenv("FIG_WIDTH", "6.3")); FONT <- Sys.getenv("FIG_FONT", "DejaVu Sans")
OUT <- file.path(HERE, Sys.getenv("FIG_OUT", "."))
dir.create(OUT, showWarnings = FALSE)

# Vertical position of a row: index of the model, plus a shift within the row.
offset_y <- function(d, shift) as.integer(d$model_lab) + shift

theme_paper <- theme_minimal(base_size = 9, base_family = FONT) +
  theme(panel.grid.minor = element_blank(), panel.grid.major.y = element_blank(),
        panel.grid.major.x = element_line(colour = GRID, linewidth = 0.3),
        axis.text = element_text(colour = INK), axis.title = element_text(colour = MUTED),
        strip.text = element_text(colour = INK, face = "bold", hjust = 0),
        strip.text.y.left = element_text(angle = 0), strip.placement = "outside",
        legend.position = "top", legend.title = element_blank(),
        legend.margin = margin(0, 0, 0, 0), plot.title.position = "plot",
        plot.title = element_text(size = 9, face = "bold"),
        plot.margin = margin(4, 8, 4, 4))

save <- function(name, plot, height) {
  ggsave(file.path(OUT, paste0(name, ".pdf")), plot, width = WIDTH, height = height,
         device = cairo_pdf)
}

## Figure 1: design, one example family (number pattern SPS, the first such family)
fam <- sentences[sentences$family == min(sentences$family[sentences$pattern == "SPS"]), ]
prefix <- function(cell) fam$prefix[fam$cell == cell]
choices <- fam[fam$cell == "V2_orc_1_l", c("sg", "pl")]
rows <- data.frame(
  label = c("Phrase\n(one clause)", "Object relative\n(two clauses)",
            "Subject relative\n(control)", "No third noun\n(exploratory)"),
  cell = c("V2_pp_1_l", "V2_orc_1_l", "V2_src_1_l", "V2_none_1_l"),
  y = c(4, 3, 2, 1))
rows$text <- vapply(rows$cell, prefix, "")
# Mark the controller N2 (the noun that V2 must agree with) in bold.
n2 <- paste0(fam$n2[1], "s")
stopifnot(all(grepl(paste0("\\b", n2, "\\b"), rows$text)))
parts <- strsplit(rows$text, n2, fixed = TRUE)
rows$expr <- vapply(parts, function(p)
  sprintf("\"%s\"*bold(\"%s\")*\"%s ___\"", p[1], n2, p[2]), "")
fig1 <- ggplot(rows) +
  annotate("rect", xmin = -0.01, xmax = 1, ymin = 0.55, ymax = 1.45, fill = "#f2f2f2") +
  geom_text(aes(x = 0, y = y, label = label), hjust = 0, size = 2.7, family = FONT,
            colour = INK, lineheight = 0.95) +
  geom_text(aes(x = 0.195, y = y, label = expr), hjust = 0, size = 2.7, family = FONT,
            colour = INK, parse = TRUE) +
  annotate("text", x = 0, y = 0.2, hjust = 0, size = 2.55, family = FONT, colour = MUTED,
           label = sprintf(paste0("Choice at ___ (V2): %s / %s. Bold: N2, the subject of V2 ",
                                  "(here plural).\nAlso varied: all “that” present or ",
                                  "absent; adverbial present or absent."),
                           choices$sg, choices$pl)) +
  scale_x_continuous(limits = c(-0.01, 1), expand = c(0, 0)) +
  scale_y_continuous(limits = c(-0.25, 4.45), expand = c(0, 0)) +
  theme_void(base_family = FONT) + theme(plot.margin = margin(4, 4, 4, 4))
save("fig1_design", fig1, 2.1)

## Figure 2: controller effect at V2 per model (long cells, with "that")
CONDS <- c(V2_pp_1_l = "Phrase", V2_src_1_l = "Subject relative (control)",
           V2_orc_1_l = "Object relative")
d <- cells[cells$cell %in% names(CONDS), ]
stopifnot(nrow(d) == 24)
d$cond <- factor(CONDS[d$cell], CONDS)
d$model_lab <- model_f(d$model); d$group <- group(d$model)
d$y <- offset_y(d, c(0.23, 0, -0.23)[as.integer(d$cond)])
fig2 <- ggplot(d, aes(effect, y, colour = cond, shape = cond)) +
  geom_linerange(aes(xmin = lo95, xmax = hi95), linewidth = 0.6,
                 orientation = "y") +
  geom_point(size = 2) +
  facet_grid(group ~ ., scales = "free_y", space = "free_y", switch = "y") +
  scale_y_continuous(breaks = function(l) seq(ceiling(l[1]), floor(l[2])),
                     labels = function(b) rev(unname(MODELS))[b], expand = expansion(add = 0.3)) +
  scale_colour_manual(values = setNames(c(BLUE, AQUA, ORANGE), CONDS)) +
  scale_shape_manual(values = setNames(c(16, 17, 15), CONDS)) +
  scale_x_continuous(limits = c(0, 80), breaks = seq(0, 80, 10), expand = c(0, 0)) +
  labs(x = "Controller effect of N2 at V2 (percentage points)\n0 = N2 ignored, 100 = always followed",
       y = NULL) +
  theme_paper + theme(strip.text.y.left = element_blank(), panel.spacing = unit(10, "pt"),
                      panel.background = element_rect(fill = NA, colour = GRID))
# Name the two groups inside the panels instead of in side strips.
fig2 <- fig2 + geom_text(data = data.frame(group = factor(GROUPS, GROUPS)), inherit.aes = FALSE,
                         aes(x = 79, y = Inf, label = group), hjust = 1, vjust = 1.5,
                         size = 2.5, colour = MUTED, family = FONT)
save("fig2_cells", fig2, 3.9)

## Figure 3: the four primary contrasts, all eight models
PRIMARY <- c(P = "P: with minus\nwithout “that”", D = "D: object rel.\nminus phrase",
             A = "A: with minus\nwithout adverbial", PxD = "P × D: interaction\nof P and D")
d <- contrasts[contrasts$contrast %in% names(PRIMARY), ]
stopifnot(nrow(d) == 32, all((d$passes_gate == "True") == !(d$model %in% FAILS)))
d$panel <- factor(PRIMARY[d$contrast], PRIMARY)
d$model_lab <- model_f(d$model); d$group <- group(d$model)
d$status <- factor(ifelse(d$passes_gate == "True", "Passes the checks",
                          "Fails a check (not counted)"),
                   c("Passes the checks", "Fails a check (not counted)"))
refs <- rbind(data.frame(panel = factor(PRIMARY, PRIMARY), x = 0, kind = "zero"),
              expand.grid(panel = factor(PRIMARY[c("P", "D", "PxD")], PRIMARY),
                          x = c(-10, 10), kind = "ten"),
              data.frame(panel = factor(PRIMARY[["A"]], PRIMARY), x = c(-15, 15), kind = "fifteen"))
fig3 <- ggplot(d, aes(estimate, model_lab)) +
  geom_vline(data = refs, aes(xintercept = x, linetype = kind), colour = "#9a9a9a",
             linewidth = 0.3, show.legend = FALSE) +
  geom_linerange(aes(xmin = lo95, xmax = hi95, colour = status), linewidth = 0.5,
                 orientation = "y") +
  geom_linerange(aes(xmin = lo90, xmax = hi90, colour = status), linewidth = 1.3,
                 orientation = "y") +
  geom_point(aes(colour = status, shape = status), size = 2, fill = "white", stroke = 0.8) +
  facet_grid(group ~ panel, scales = "free_y", space = "free_y",
             labeller = labeller(group = function(x) rep("", length(x)))) +
  scale_colour_manual(values = c(BLUE, "#7a7a7a")) +
  scale_shape_manual(values = c(16, 21)) +
  scale_linetype_manual(values = c(zero = "solid", ten = "dotted", fifteen = "dashed")) +
  scale_x_continuous(breaks = seq(-40, 20, 20)) +
  labs(x = "Difference in controller effect at V2 (percentage points)", y = NULL) +
  theme_paper + theme(panel.spacing.x = unit(8, "pt"), panel.spacing.y = unit(8, "pt"),
                      strip.text.x = element_text(size = 8, vjust = 0),
                      strip.text.y = element_blank(),
                      panel.background = element_rect(fill = NA, colour = GRID))
save("fig3_contrasts", fig3, 3.0)

## Figure 4: cost of the second clause with present- and past-tense V3
# Same sign as contrast D (object relative minus phrase); primary.csv stores phrase minus object.
past <- contrasts[contrasts$contrast == "D" & contrasts$model %in% present$model, ]
TENSE <- c("V3 present (follow-up)", "V3 past (main study)")
d <- rbind(data.frame(model = present$model, estimate = -present$estimate,
                      lo95 = -present$hi95, hi95 = -present$lo95, tense = TENSE[1]),
           data.frame(past[c("model", "estimate", "lo95", "hi95")], tense = TENSE[2]))
stopifnot(nrow(d) == 8, all(present$verdict == "effect"))
d$tense <- factor(d$tense, TENSE)
d$model_lab <- model_f(d$model)
levels(d$model_lab)[levels(d$model_lab) == "Qwen2.5-3B"] <- "Qwen2.5-3B †"
d$model_lab <- droplevels(d$model_lab)
d$y <- as.integer(d$model_lab) + c(0.14, -0.14)[as.integer(d$tense)]
fig4 <- ggplot(d, aes(estimate, y, colour = tense, shape = tense)) +
  geom_vline(xintercept = 0, colour = "#9a9a9a", linewidth = 0.3) +
  geom_vline(xintercept = -10, colour = "#9a9a9a", linewidth = 0.3, linetype = "dotted") +
  geom_linerange(aes(xmin = lo95, xmax = hi95), linewidth = 0.6,
                 orientation = "y") +
  geom_point(size = 2) +
  scale_colour_manual(values = setNames(c(BLUE, ORANGE), TENSE)) +
  scale_shape_manual(values = setNames(c(16, 15), TENSE)) +
  scale_y_continuous(breaks = seq_along(levels(d$model_lab)), labels = levels(d$model_lab)) +
  scale_x_continuous(limits = c(-55, 2), breaks = seq(-50, 0, 10)) +
  labs(x = "Object relative minus phrase, controller effect at V2 (percentage points)", y = NULL) +
  theme_paper + theme(panel.background = element_rect(fill = NA, colour = GRID))
save("fig4_tense", fig4, 2.3)

## Figure 5 (exploratory): adding a third noun, then a second clause
STEPS <- c(V2_none_1_l = "No third\nnoun", V2_pp_1_l = "Third noun\nin a phrase",
           V2_orc_1_l = "Object\nrelative")
d <- cells[cells$cell %in% names(STEPS) & !(cells$model %in% FAILS), ]
stopifnot(nrow(d) == 18)
d$step <- factor(STEPS[d$cell], STEPS)
d$model_lab <- factor(MODELS[d$model], MODELS[!(names(MODELS) %in% FAILS)])
fig5 <- ggplot(d, aes(step, effect, group = model)) +
  geom_blank() +
  annotate("rect", xmin = 0.7, xmax = 2, ymin = -Inf, ymax = Inf, fill = "#f2f2f2") +
  geom_line(data = d[d$cell != "V2_orc_1_l", ], colour = INK, linewidth = 0.6,
            linetype = "dashed") +
  geom_line(data = d[d$cell != "V2_none_1_l", ], colour = INK, linewidth = 0.6) +
  geom_errorbar(aes(ymin = lo95, ymax = hi95), width = 0.08, colour = INK, linewidth = 0.4) +
  geom_point(size = 1.8, colour = INK) +
  facet_wrap(~ model_lab, nrow = 2) +
  scale_y_continuous(limits = c(0, 100), breaks = seq(0, 100, 25), expand = c(0, 0)) +
  labs(x = NULL, y = "Controller effect of N2 at V2\n(percentage points)") +
  theme_paper + theme(panel.grid.major.x = element_blank(),
                      panel.grid.major.y = element_line(colour = GRID, linewidth = 0.3),
                      axis.text.x = element_text(size = 7.5, lineheight = 0.9),
                      panel.background = element_rect(fill = NA, colour = GRID),
                      panel.spacing = unit(12, "pt"))
save("fig5_third_noun", fig5, 3.6)

## Figure 6 (exploratory): weight of the first and of the middle noun at V2
# Values written by ../analysis/make_tables.py from the raw scores.
n <- read("analysis/tables/nouns.csv")
STRUCT <- c(none = "No third noun", pp = "Phrase", orc = "Object relative")
ADVL <- c(l = "With adverbial", s = "Without adverbial")
n <- n[n$noun %in% 1:2 & grepl("^V2_(none|pp|orc)_1_[sl]$", n$cell) & !(n$model %in% FAILS), ]
stopifnot(nrow(n) == 6 * 3 * 2 * 2)
n$struct <- factor(STRUCT[sub("^V2_([a-z]+)_1_.$", "\\1", n$cell)], STRUCT)
n$adv <- factor(ADVL[substring(n$cell, nchar(n$cell))], ADVL)
NOUN <- c("N1: first noun", "N2: subject of the middle verb")
n$who <- factor(NOUN[n$noun], NOUN)
n$model_lab <- factor(MODELS[n$model], rev(unname(MODELS[!(names(MODELS) %in% FAILS)])))
n$y <- as.integer(n$model_lab) + c(0.14, -0.14)[as.integer(n$who)]
fig6 <- ggplot(n, aes(effect, y, colour = who, shape = who)) +
  geom_linerange(aes(xmin = lo95, xmax = hi95), linewidth = 0.6, orientation = "y") +
  geom_point(size = 1.8) +
  facet_grid(adv ~ struct) +
  scale_y_continuous(breaks = seq_along(levels(n$model_lab)), labels = levels(n$model_lab),
                     expand = expansion(add = 0.4)) +
  scale_x_continuous(limits = c(-5, 100), breaks = seq(0, 100, 25), expand = c(0, 0)) +
  scale_colour_manual(values = setNames(c(ORANGE, BLUE), NOUN)) +
  scale_shape_manual(values = setNames(c(15, 16), NOUN)) +
  labs(x = "Weight in the choice at V2 (percentage points)", y = NULL) +
  theme_paper + theme(panel.spacing = unit(10, "pt"), strip.text = element_text(size = 8, face = "bold"),
                      panel.background = element_rect(fill = NA, colour = GRID))
save("fig6_nouns", fig6, 3.4)

# Ranges quoted in captions.md, printed so that they can be compared.
w <- reshape(d[c("model", "cell", "effect")], idvar = "model", timevar = "cell", direction = "wide")
rng <- function(x) sprintf("%.1f to %.1f", min(x), max(x))
cat("third noun loss:", rng(w$effect.V2_none_1_l - w$effect.V2_pp_1_l), "\n")
cat("no noun / phrase / object relative:", rng(w$effect.V2_none_1_l), "/",
    rng(w$effect.V2_pp_1_l), "/", rng(w$effect.V2_orc_1_l), "\n")
