# Mixed-model condition of the primary rule (main words, long cells, V3 present), as mainstudy/mixed.R.
# Usage: Rscript mixed.R RAW_DIR OUT_CSV   (in tense_words/). Sign: phrase minus object relative.
suppressMessages(library(lme4))
args <- commandArgs(trailingOnly = TRUE)
sent <- read.csv(gzfile("data/sentences.csv.gz"))
sent <- sent[sent$words == "main", ]
fam <- sent[!duplicated(sent$family), c("family", "pattern", "n1", "n2", "n3", "v2", "v3")]
fam$num <- ifelse(substr(fam$pattern, 2, 2) == "P", 0.5, -0.5)
result <- NULL
for (model in c("gpt2", "pythia410", "qwen1.5b", "qwen3b")) {
  file <- file.path(args[1], paste0(model, ".csv.gz"))
  if (!file.exists(file)) next
  raw <- read.csv(gzfile(file))
  raw <- raw[raw$words == "main", ]
  raw$d <- raw$lp_pl - raw$lp_sg
  side <- function(cell) { r <- raw[raw$cell == cell, ]; r$d[match(fam$family, r$family)] }
  fam$y <- side("E_l") - side("B_pres_l")
  fit <- lmer(y ~ num + (1 | n1) + (num || n2) + (1 | n3) + (num || v2) + (num || v3), data = fam,
              control = lmerControl(optimizer = "bobyqa"))
  est <- fixef(fit)[["num"]]
  se <- sqrt(vcov(fit)["num", "num"])
  result <- rbind(result, data.frame(model = model, estimate = est, lo95 = est - 2 * se,
                                     hi95 = est + 2 * se, singular = isSingular(fit)))
}
write.csv(result, args[2], row.names = FALSE)
