# Sensitivity analysis of the primary contrasts: linear mixed model on lp(plural) - lp(singular).
# Usage: Rscript mixed.R RAW_DIR OUT_CSV
# A contrast of controller effects is the interaction of the controller number (-0.5 singular,
# +0.5 plural) with the contrast code. Estimates are in log-probability units, not points.
# Each contrast is fitted on the family-level difference of the two sides, with random intercepts
# for the three nouns and two verbs and random slopes of the number by controller noun and verbs.
suppressMessages(library(lme4))
args <- commandArgs(trailingOnly = TRUE)
sent <- read.csv(gzfile("data/sentences.csv.gz"))
fam <- sent[!duplicated(sent$family), c("family", "pattern", "n1", "n2", "n3", "v2", "v3")]
fam$num <- ifelse(substr(fam$pattern, 2, 2) == "P", 0.5, -0.5)
cells <- function(s, t, n) paste0("V2_", as.vector(outer(as.vector(outer(s, t, paste, sep = "_")), n, paste, sep = "_")))
mean_of <- function(plus, minus) c(setNames(rep(1 / length(plus), length(plus)), plus),
                                   setNames(rep(-1 / length(minus), length(minus)), minus))
contrasts <- list(
  P = mean_of(cells(c("pp", "orc"), 1, c("s", "l")), cells(c("pp", "orc"), 0, c("s", "l"))),
  D = mean_of("V2_orc_1_l", "V2_pp_1_l"),
  A = mean_of(c("V2_pp_1_l", "V2_orc_1_l"), c("V2_pp_1_s", "V2_orc_1_s")),
  PxD = c(V2_orc_1_l = 1, V2_orc_0_l = -1, V2_pp_1_l = -1, V2_pp_0_l = 1))
result <- NULL
for (file in list.files(args[1], pattern = "^[^_]+\\.csv\\.gz$", full.names = TRUE)) {
  raw <- read.csv(gzfile(file))
  raw$d <- raw$lp_pl - raw$lp_sg
  for (name in names(contrasts)) {
    w <- contrasts[[name]]
    total <- numeric(nrow(fam))
    for (cell in names(w)) {
      r <- raw[raw$cell == cell, ]
      total <- total + w[[cell]] * r$d[match(fam$family, r$family)]
    }
    fam$y <- total
    fit <- lmer(y ~ num + (1 | n1) + (num || n2) + (1 | n3) + (num || v2) + (num || v3), data = fam,
                control = lmerControl(optimizer = "bobyqa"))
    est <- fixef(fit)[["num"]]
    se <- sqrt(vcov(fit)["num", "num"])
    result <- rbind(result, data.frame(model = sub("\\.csv\\.gz$", "", basename(file)), contrast = name,
                                       estimate = est, lo95 = est - 2 * se, hi95 = est + 2 * se,
                                       singular = isSingular(fit)))
  }
}
write.csv(result, args[2], row.names = FALSE)
