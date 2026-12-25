suppressPackageStartupMessages({
  library(ggplot2)
  library(patchwork)
  library(scales)
})

setwd("C:/Users/Administrator/Documents/deepseek-harness/default-workspace/nhanes_fairness")
outdir <- "figures_v3"
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

out_lab <- c(HTN = "Hypertension", DIAB = "Diabetes", DEPR = "Depression")
out_col <- c(HTN = "#0072B2", DIAB = "#D55E00", DEPR = "#009E73")
out_col_lab <- setNames(unname(out_col), unname(out_lab))
mod_col <- c("Logistic" = "#0072B2", "Qwen4-35B" = "#D55E00", "Muse-30B reasoning" = "#009E73")

theme_pub <- function(base = 8.5) {
  theme_bw(base_size = base) +
    theme(
      panel.grid.minor = element_blank(),
      panel.grid.major = element_line(linewidth = 0.25, colour = "grey90"),
      panel.border = element_rect(linewidth = 0.5, colour = "grey30"),
      strip.background = element_rect(fill = "grey96", colour = "grey30", linewidth = 0.4),
      strip.text = element_text(face = "bold", size = base),
      axis.text = element_text(colour = "grey15"),
      axis.title = element_text(colour = "grey10"),
      legend.position = "top",
      legend.title = element_blank(),
      legend.key.width = unit(0.9, "lines"),
      plot.tag = element_text(face = "bold", size = base + 2)
    )
}

# ---------------- Figure 1: AUC with 95% CI ----------------
d1 <- read.csv("fig1_auc_v2.csv")
d1$outcome <- factor(d1$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d1$model <- factor(d1$model, levels = c("Logistic", "Qwen4-35B", "Muse-30B reasoning"))
d1$label <- sprintf("%.3f", d1$auc)
p1 <- ggplot(d1, aes(x = outcome, y = auc, colour = model)) +
  geom_errorbar(aes(ymin = lo, ymax = hi), position = position_dodge(width = 0.42), width = 0.12, linewidth = 0.45) +
  geom_point(position = position_dodge(width = 0.42), size = 2.4) +
  geom_text(aes(label = label), position = position_dodge(width = 0.42), vjust = -1.1, size = 2.5, show.legend = FALSE) +
  scale_colour_manual(values = mod_col) +
  coord_cartesian(ylim = c(0.55, 0.90)) +
  labs(x = NULL, y = "AUC (95% CI)") +
  theme_pub()
ggsave(file.path(outdir, "Figure1_auc_comparison.pdf"), p1, device = cairo_pdf, width = 160, height = 105, units = "mm")
ggsave(file.path(outdir, "Figure1_auc_comparison.tiff"), p1, device = "tiff", width = 160, height = 105, units = "mm", dpi = 300, compression = "lzw")

# ---------------- Figure 2: prompt sensitivity (AUC + positive rate) ----------------
d2 <- read.csv("fig2_prompt_v2.csv")
d2$outcome <- factor(d2$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d2$prompt <- factor(d2$prompt, levels = c("basic", "criteria", "fewshot"), labels = c("Basic", "With definition", "Few-shot"))
long2 <- rbind(
  data.frame(outcome = d2$outcome, prompt = d2$prompt, panel = "A. AUC", value = d2$auc, lab = sprintf("%.3f", d2$auc)),
  data.frame(outcome = d2$outcome, prompt = d2$prompt, panel = "B. Classified positive (%)", value = d2$yes_rate * 100, lab = "")
)
obs2 <- data.frame(outcome = factor(c("Hypertension", "Diabetes", "Depression"), levels = out_lab),
                   yint = c(55.0, 16.3, 12.7))
p2 <- ggplot(long2, aes(x = prompt, y = value, colour = outcome, group = outcome)) +
  geom_line(linewidth = 0.55) + geom_point(size = 2.0) +
  facet_wrap(~ panel, scales = "free_y", nrow = 1) +
  scale_colour_manual(values = out_col_lab) +
  labs(x = NULL, y = NULL) +
  theme_pub() + theme(axis.text.x = element_text(size = 7))
ggsave(file.path(outdir, "Figure2_prompt_sensitivity.pdf"), p2, device = cairo_pdf, width = 170, height = 90, units = "mm")
ggsave(file.path(outdir, "Figure2_prompt_sensitivity.tiff"), p2, device = "tiff", width = 170, height = 90, units = "mm", dpi = 300, compression = "lzw")

# ---------------- Figure 3: calibration curves ----------------
d5 <- read.csv("fig5_calibration_v2.csv")
d5$outcome <- factor(d5$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d5$model <- factor(d5$model, levels = c("Logistic", "Qwen4 raw", "Qwen4 Platt"))
cal_col <- c("Logistic" = "#0072B2", "Qwen4 raw" = "#D55E00", "Qwen4 Platt" = "#009E73")
p3 <- ggplot(d5, aes(x = mean_pred, y = observed, colour = model, linetype = model)) +
  geom_abline(slope = 1, intercept = 0, linewidth = 0.35, colour = "grey45") +
  geom_line(linewidth = 0.55) + geom_point(size = 1.4) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = cal_col) +
  scale_linetype_manual(values = c("Logistic" = "solid", "Qwen4 raw" = "solid", "Qwen4 Platt" = "dashed")) +
  coord_equal(xlim = c(0, 1), ylim = c(0, 1)) +
  labs(x = "Mean predicted probability (quintile)", y = "Observed proportion") +
  theme_pub() + theme(axis.text.x = element_text(size = 7))
ggsave(file.path(outdir, "Figure3_calibration.pdf"), p3, device = cairo_pdf, width = 183, height = 80, units = "mm")
ggsave(file.path(outdir, "Figure3_calibration.tiff"), p3, device = "tiff", width = 183, height = 80, units = "mm", dpi = 300, compression = "lzw")

# ---------------- Figure 4: predicted vs observed positive rate ----------------
d3 <- read.csv("fig3_posrate_v2.csv")
d3$outcome <- factor(d3$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d3$group <- factor(d3$group, levels = c("Observed prevalence", "Qwen4-35B basic", "Muse-30B reasoning"))
d3$rate <- d3$rate * 100
p4 <- ggplot(d3, aes(x = outcome, y = rate, colour = group, shape = group)) +
  geom_point(position = position_dodge(width = 0.5), size = 2.5) +
  scale_colour_manual(values = c("Observed prevalence" = "grey25", "Qwen4-35B basic" = "#D55E00", "Muse-30B reasoning" = "#009E73")) +
  scale_shape_manual(values = c("Observed prevalence" = 18, "Qwen4-35B basic" = 16, "Muse-30B reasoning" = 17)) +
  labs(x = NULL, y = "Classified positive (%)") +
  theme_pub()
ggsave(file.path(outdir, "Figure4_positive_rate.pdf"), p4, device = cairo_pdf, width = 160, height = 95, units = "mm")
ggsave(file.path(outdir, "Figure4_positive_rate.tiff"), p4, device = "tiff", width = 160, height = 95, units = "mm", dpi = 300, compression = "lzw")

# ---------------- Figure 5: age subgroup ----------------
d4 <- read.csv("fig4_age_v2.csv")
d4$outcome <- factor(d4$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d4$age <- factor(d4$age, levels = c("18-40", "41-60", "61-80"))
d4$series <- factor(d4$series, levels = c("Observed", "qwen", "muse"), labels = c("Observed", "Qwen4-35B", "Muse-30B"))
p5 <- ggplot(d4, aes(x = age, y = rate * 100, colour = series, group = series)) +
  geom_line(linewidth = 0.6) + geom_point(size = 1.6) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = c("Observed" = "grey35", "Qwen4-35B" = "#D55E00", "Muse-30B" = "#009E73")) +
  labs(x = "Age group (years)", y = "Classified positive (%)") +
  theme_pub() + theme(axis.text.x = element_text(size = 7))
ggsave(file.path(outdir, "Figure5_age_subgroup.pdf"), p5, device = cairo_pdf, width = 183, height = 85, units = "mm")
ggsave(file.path(outdir, "Figure5_age_subgroup.tiff"), p5, device = "tiff", width = 183, height = 85, units = "mm", dpi = 300, compression = "lzw")

# ---------------- Figure 6: decision curves ----------------
d6 <- read.csv("v2_dca.csv")
d6$outcome <- factor(d6$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
long <- rbind(
  data.frame(outcome = d6$outcome, threshold = d6$threshold, nb = d6$Logistic, model = "Logistic"),
  data.frame(outcome = d6$outcome, threshold = d6$threshold, nb = d6$Qwen_raw, model = "Qwen4 raw"),
  data.frame(outcome = d6$outcome, threshold = d6$threshold, nb = d6$Qwen_Platt, model = "Qwen4 Platt"),
  data.frame(outcome = d6$outcome, threshold = d6$threshold, nb = d6$Muse, model = "Muse-30B"),
  data.frame(outcome = d6$outcome, threshold = d6$threshold, nb = d6$treat_all, model = "Treat all"),
  data.frame(outcome = d6$outcome, threshold = d6$threshold, nb = d6$treat_none, model = "Treat none")
)
long$model <- factor(long$model, levels = c("Logistic", "Qwen4 raw", "Qwen4 Platt", "Muse-30B", "Treat all", "Treat none"))
dca_col <- c("Logistic" = "#0072B2", "Qwen4 raw" = "#D55E00", "Qwen4 Platt" = "#009E73", "Muse-30B" = "#CC79A7", "Treat all" = "grey60", "Treat none" = "grey20")
p6 <- ggplot(long, aes(x = threshold, y = nb, colour = model, linetype = model)) +
  geom_line(linewidth = 0.5) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = dca_col) +
  scale_linetype_manual(values = c("Logistic" = "solid", "Qwen4 raw" = "solid", "Qwen4 Platt" = "dashed", "Muse-30B" = "solid", "Treat all" = "dotted", "Treat none" = "solid")) +
  guides(colour = guide_legend(nrow = 1), linetype = guide_legend(nrow = 1)) +
  coord_cartesian(ylim = c(-0.05, 0.55)) +
  labs(x = "Threshold probability", y = "Net benefit") +
  theme_pub() + theme(axis.text.x = element_text(size = 7), legend.text = element_text(size = 7))
ggsave(file.path(outdir, "Figure6_decision_curve.pdf"), p6, device = cairo_pdf, width = 183, height = 90, units = "mm")
ggsave(file.path(outdir, "Figure6_decision_curve.tiff"), p6, device = "tiff", width = 183, height = 90, units = "mm", dpi = 300, compression = "lzw")

# ---------------- Figure 7: subgroup forest (sex + education) ----------------
d7 <- read.csv("v2_fairness.csv")
d7 <- d7[d7$variable %in% c("sex", "edu3"), ]
d7$outcome <- factor(d7$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d7$level <- factor(d7$level, levels = c("Male", "Female", "<High school", "High school", "Some college+"))
d7$model <- factor(d7$model, levels = c("qwen", "muse"), labels = c("Qwen4-35B", "Muse-30B"))
p7 <- ggplot(d7, aes(x = bacc, y = level, colour = model)) +
  geom_vline(xintercept = 0.5, linetype = "dashed", linewidth = 0.3, colour = "grey55") +
  geom_errorbar(aes(xmin = bacc_lo, xmax = bacc_hi), width = 0.22, linewidth = 0.4, orientation = "y", position = position_dodge(width = 0.5)) +
  geom_point(size = 1.5, position = position_dodge(width = 0.5)) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = c("Qwen4-35B" = "#D55E00", "Muse-30B" = "#009E73")) +
  coord_cartesian(xlim = c(0.25, 1.0)) +
  labs(x = "Balanced accuracy (95% CI)", y = NULL) +
  theme_pub() + theme(axis.text.x = element_text(size = 7))
ggsave(file.path(outdir, "Figure7_subgroup_forest.pdf"), p7, device = cairo_pdf, width = 183, height = 105, units = "mm")
ggsave(file.path(outdir, "Figure7_subgroup_forest.tiff"), p7, device = "tiff", width = 183, height = 105, units = "mm", dpi = 300, compression = "lzw")

cat("figures v3 done\n")
