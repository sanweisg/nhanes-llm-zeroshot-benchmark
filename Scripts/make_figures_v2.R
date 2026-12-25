suppressPackageStartupMessages(library(ggplot2))

setwd("C:/Users/Administrator/Documents/deepseek-harness/default-workspace/nhanes_fairness")
outdir <- "figures_v2"
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

out_lab <- c(HTN = "Hypertension", DIAB = "Diabetes", DEPR = "Depression")
cols <- c("Logistic" = "#0072B2", "Qwen4-35B" = "#D55E00", "Muse-30B reasoning" = "#009E73")

d1 <- read.csv("fig1_auc_v2.csv")
d1$outcome <- factor(d1$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d1$model <- factor(d1$model, levels = c("Logistic", "Qwen4-35B", "Muse-30B reasoning"))
p1 <- ggplot(d1, aes(x = outcome, y = auc, colour = model)) +
  geom_errorbar(aes(ymin = lo, ymax = hi), position = position_dodge(width = 0.45), width = 0.15, linewidth = 0.4) +
  geom_point(position = position_dodge(width = 0.45), size = 2.2) +
  scale_colour_manual(values = cols, name = NULL) +
  coord_cartesian(ylim = c(0.5, 1.0)) +
  labs(x = NULL, y = "AUC (95% CI)") +
  theme_bw(base_size = 9) +
  theme(panel.grid.minor = element_blank(), panel.grid.major.x = element_blank(),
        legend.position = "top", legend.key.width = unit(0.8, "lines"))
ggsave(file.path(outdir, "fig1_auc_comparison.pdf"), p1, device = cairo_pdf, width = 160, height = 105, units = "mm")
ggsave(file.path(outdir, "fig1_auc_comparison.tiff"), p1, device = "tiff", width = 160, height = 105, units = "mm", dpi = 300, compression = "lzw")

d2 <- read.csv("fig2_prompt_v2.csv")
d2$outcome <- factor(d2$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d2$prompt <- factor(d2$prompt, levels = c("basic", "criteria", "fewshot"),
                    labels = c("Basic", "With definition", "Few-shot"))
p2 <- ggplot(d2, aes(x = outcome, y = auc, fill = prompt)) +
  geom_col(position = position_dodge(width = 0.75), width = 0.68, colour = "black", linewidth = 0.2) +
  scale_fill_manual(values = c("Basic" = "#56B4E9", "With definition" = "#E69F00", "Few-shot" = "#CC79A7"), name = "Prompt") +
  coord_cartesian(ylim = c(0.5, 1.0)) +
  labs(x = NULL, y = "AUC") +
  theme_bw(base_size = 9) +
  theme(panel.grid.minor = element_blank(), panel.grid.major.x = element_blank(),
        legend.position = "top")
ggsave(file.path(outdir, "fig2_prompt_sensitivity.pdf"), p2, device = cairo_pdf, width = 160, height = 100, units = "mm")
ggsave(file.path(outdir, "fig2_prompt_sensitivity.tiff"), p2, device = "tiff", width = 160, height = 100, units = "mm", dpi = 300, compression = "lzw")

d3 <- read.csv("fig3_posrate_v2.csv")
d3$outcome <- factor(d3$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d3$group <- factor(d3$group, levels = c("Observed prevalence", "Qwen4-35B basic", "Muse-30B reasoning"))
p3 <- ggplot(d3, aes(x = outcome, y = rate * 100, fill = group)) +
  geom_col(position = position_dodge(width = 0.75), width = 0.68, colour = "black", linewidth = 0.2) +
  scale_fill_manual(values = c("Observed prevalence" = "#999999", "Qwen4-35B basic" = "#D55E00", "Muse-30B reasoning" = "#009E73"), name = NULL) +
  labs(x = NULL, y = "Predicted positive (%)") +
  theme_bw(base_size = 9) +
  theme(panel.grid.minor = element_blank(), panel.grid.major.x = element_blank(),
        legend.position = "top")
ggsave(file.path(outdir, "fig3_positive_rate.pdf"), p3, device = cairo_pdf, width = 160, height = 100, units = "mm")
ggsave(file.path(outdir, "fig3_positive_rate.tiff"), p3, device = "tiff", width = 160, height = 100, units = "mm", dpi = 300, compression = "lzw")

d4 <- read.csv("fig4_age_v2.csv")
d4$outcome <- factor(d4$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d4$age <- factor(d4$age, levels = c("18-40", "41-60", "61-80"))
d4$series <- factor(d4$series, levels = c("Observed", "qwen", "muse"), labels = c("Observed", "Qwen4-35B basic", "Muse-30B reasoning"))
p4 <- ggplot(d4, aes(x = age, y = rate * 100, colour = series, group = series)) +
  geom_line(linewidth = 0.6) + geom_point(size = 1.6) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = c("Observed" = "#999999", "Qwen4-35B basic" = "#D55E00", "Muse-30B reasoning" = "#009E73"), name = NULL) +
  labs(x = "Age group (years)", y = "Predicted positive (%)") +
  theme_bw(base_size = 8.5) +
  theme(panel.grid.minor = element_blank(), legend.position = "top", strip.background = element_rect(fill = "white"))
ggsave(file.path(outdir, "fig4_age_subgroup.pdf"), p4, device = cairo_pdf, width = 183, height = 95, units = "mm")
ggsave(file.path(outdir, "fig4_age_subgroup.tiff"), p4, device = "tiff", width = 183, height = 95, units = "mm", dpi = 300, compression = "lzw")

cat("figures v2 done\n")
