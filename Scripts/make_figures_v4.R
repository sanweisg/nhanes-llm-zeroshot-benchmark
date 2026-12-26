suppressPackageStartupMessages({
  library(ggplot2)
  library(patchwork)
  library(scales)
})

setwd("C:/Users/Administrator/Documents/deepseek-harness/default-workspace/nhanes_fairness")
outdir <- "figures_v4"
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

FONT <- "Arial"
NAVY  <- "#1F4E79"
BRICK <- "#C8553D"
SAGE  <- "#3F7D5A"
AMBER <- "#D99A3D"
GREY  <- "#7F7F7F"

out_lab <- c(HTN = "Hypertension", DIAB = "Diabetes", DEPR = "Depression")
out_col_lab <- c("Hypertension" = NAVY, "Diabetes" = BRICK, "Depression" = SAGE)
mod_col <- c("Logistic" = NAVY, "Qwen4-35B" = BRICK, "Muse-30B" = SAGE)
cal_col <- c("Logistic" = NAVY, "Qwen4 raw" = BRICK, "Qwen4 Platt" = AMBER)

theme_premium <- function(base = 9) {
  theme_minimal(base_size = base, base_family = FONT) +
    theme(
      panel.grid.minor = element_blank(),
      panel.grid.major.x = element_blank(),
      panel.grid.major.y = element_line(linewidth = 0.22, colour = "grey90"),
      axis.line = element_line(linewidth = 0.35, colour = "grey25"),
      axis.ticks = element_line(linewidth = 0.3, colour = "grey25"),
      axis.ticks.length = unit(1.6, "pt"),
      axis.text = element_text(colour = "grey20", size = base - 1),
      axis.title = element_text(colour = "grey10", size = base),
      strip.text = element_text(face = "bold", colour = "grey10", hjust = 0, size = base),
      strip.placement = "outside",
      legend.position = "top",
      legend.title = element_blank(),
      legend.key.width = unit(1.15, "lines"),
      legend.key.height = unit(0.85, "lines"),
      legend.text = element_text(size = base - 1),
      legend.margin = margin(b = -2),
      plot.margin = margin(6, 10, 6, 6),
      plot.tag = element_text(face = "bold", size = base + 3, family = FONT)
    )
}

save_all <- function(p, name, w, h) {
  ggsave(file.path(outdir, paste0(name, ".pdf")), p, device = cairo_pdf, width = w, height = h, units = "mm")
  ggsave(file.path(outdir, paste0(name, ".tiff")), p, device = "tiff", width = w, height = h, units = "mm", dpi = 300, compression = "lzw", type = "cairo")
  ggsave(file.path(outdir, paste0(name, "_preview.png")), p, device = "png", width = w, height = h, units = "mm", dpi = 220, type = "cairo")
}

# ---------------- Figure 1: AUC with 95% CI (forest-style) ----------------
d1 <- read.csv("fig1_auc_v2.csv")
d1$outcome <- factor(d1$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d1$model <- factor(d1$model, levels = c("Muse-30B reasoning", "Qwen4-35B", "Logistic"),
                   labels = c("Muse-30B", "Qwen4-35B", "Logistic"))
p1 <- ggplot(d1, aes(x = auc, y = model, colour = model)) +
  geom_errorbar(aes(xmin = lo, xmax = hi), width = 0, linewidth = 0.55, orientation = "y") +
  geom_point(size = 2.3) +
  geom_text(aes(x = hi, label = sprintf("%.3f", auc)), hjust = -0.18, vjust = 0.35,
            size = 2.55, family = FONT, show.legend = FALSE) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = mod_col, guide = "none") +
  scale_x_continuous(limits = c(0.55, 0.96), breaks = c(0.6, 0.7, 0.8, 0.9), expand = expansion(mult = c(0.01, 0.01))) +
  labs(x = "AUC (95% CI)", y = NULL) +
  theme_premium() +
  theme(panel.grid.major.y = element_blank(),
        axis.line.y = element_blank(),
        axis.ticks.y = element_blank())
save_all(p1, "Figure1_auc_comparison", 178, 72)

# ---------------- Figure 2: prompt sensitivity (AUC + positive rate) ----------------
d2 <- read.csv("fig2_prompt_v2.csv")
d2$outcome <- factor(d2$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d2$prompt <- factor(d2$prompt, levels = c("basic", "criteria", "fewshot"), labels = c("Basic", "Definition", "Few-shot"))
long2 <- rbind(
  data.frame(outcome = d2$outcome, prompt = d2$prompt, panel = "A  AUC", value = d2$auc, lab = sprintf("%.3f", d2$auc)),
  data.frame(outcome = d2$outcome, prompt = d2$prompt, panel = "B  Classified positive (%)", value = d2$yes_rate * 100, lab = "")
)
long2$panel <- factor(long2$panel, levels = c("A  AUC", "B  Classified positive (%)"))
obs2 <- data.frame(outcome = factor(c("Hypertension", "Diabetes", "Depression"), levels = out_lab),
                   yint = c(55.0, 16.3, 12.7),
                   panel = factor("B  Classified positive (%)", levels = c("A  AUC", "B  Classified positive (%)")))
p2 <- ggplot(long2, aes(x = prompt, y = value, colour = outcome, group = outcome)) +
  geom_hline(data = obs2, aes(yintercept = yint, colour = outcome), linetype = "22", linewidth = 0.35, alpha = 0.55, show.legend = FALSE) +
  geom_line(linewidth = 0.6) +
  geom_point(size = 1.9) +
  facet_wrap(~ panel, scales = "free_y", nrow = 1) +
  scale_colour_manual(values = out_col_lab) +
  scale_y_continuous(expand = expansion(mult = c(0.08, 0.10))) +
  labs(x = NULL, y = NULL) +
  theme_premium() +
  theme(panel.grid.major.y = element_line(linewidth = 0.22, colour = "grey92"))
save_all(p2, "Figure2_prompt_sensitivity", 172, 82)

# ---------------- Figure 3: calibration curves ----------------
d5 <- read.csv("fig5_calibration_v2.csv")
d5$outcome <- factor(d5$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d5$model <- factor(d5$model, levels = c("Logistic", "Qwen4 raw", "Qwen4 Platt"))
p3 <- ggplot(d5, aes(x = mean_pred, y = observed, colour = model, linetype = model)) +
  geom_abline(slope = 1, intercept = 0, linewidth = 0.4, colour = "grey55", linetype = "solid") +
  annotate("text", x = 0.76, y = 0.845, label = "Ideal", angle = 45,
           size = 2.4, colour = "grey45", family = FONT, hjust = 0) +
  geom_line(linewidth = 0.55) +
  geom_point(size = 1.5, stroke = 0) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = cal_col) +
  scale_linetype_manual(values = c("Logistic" = "solid", "Qwen4 raw" = "solid", "Qwen4 Platt" = "22")) +
  scale_x_continuous(limits = c(0, 1), breaks = c(0, 0.25, 0.5, 0.75, 1), labels = c("0", "0.25", "0.50", "0.75", "1.00")) +
  scale_y_continuous(limits = c(0, 1), breaks = c(0, 0.25, 0.5, 0.75, 1), labels = c("0", "0.25", "0.50", "0.75", "1.00")) +
  coord_equal() +
  labs(x = "Mean predicted probability (quintile)", y = "Observed proportion") +
  theme_premium() +
  theme(panel.grid.major.y = element_blank(),
        panel.grid.major.x = element_line(linewidth = 0.22, colour = "grey92"),
        axis.line = element_line(linewidth = 0.35, colour = "grey25"))
save_all(p3, "Figure3_calibration", 183, 78)

# ---------------- Figure 4: predicted vs observed positive rate (dumbbell) ----------------
d3 <- read.csv("fig3_posrate_v2.csv")
d3$outcome <- factor(d3$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d3$rate <- d3$rate * 100
obs4 <- d3[d3$group == "Observed prevalence", c("outcome", "rate")]
names(obs4) <- c("outcome", "obs")
d3 <- merge(d3, obs4, by = "outcome")
d3$model <- ifelse(d3$group == "Observed prevalence", "Observed",
                   ifelse(d3$group == "Qwen4-35B basic", "Qwen4-35B", "Muse-30B"))
d3$model <- factor(d3$model, levels = c("Observed", "Qwen4-35B", "Muse-30B"))
d3$xpos <- as.numeric(d3$outcome) + ifelse(d3$model == "Observed", 0, ifelse(d3$model == "Qwen4-35B", -0.17, 0.17))
seg4 <- d3[d3$model != "Observed", ]
p4 <- ggplot(d3, aes(x = xpos, y = rate, colour = model, shape = model)) +
  geom_hline(yintercept = c(0), linewidth = 0.3, colour = "grey70") +
  geom_segment(data = seg4, aes(x = xpos, xend = xpos, y = obs, yend = rate, colour = model),
               linewidth = 0.5, alpha = 0.45, show.legend = FALSE) +
  geom_point(size = 2.6, stroke = 0) +
  geom_text(data = seg4, aes(label = sprintf("%+.1f", round(rate, 1) - round(obs, 1))), vjust = -0.9,
            size = 2.35, family = FONT, show.legend = FALSE) +
  scale_colour_manual(values = c("Observed" = GREY, "Qwen4-35B" = BRICK, "Muse-30B" = SAGE)) +
  scale_shape_manual(values = c("Observed" = 18, "Qwen4-35B" = 16, "Muse-30B" = 17)) +
  scale_x_continuous(breaks = 1:3, labels = out_lab, expand = expansion(mult = c(0.10, 0.06))) +
  scale_y_continuous(limits = c(0, 85), expand = expansion(mult = c(0, 0.02))) +
  labs(x = NULL, y = "Classified positive (%)") +
  theme_premium() +
  theme(axis.line.x = element_blank(), axis.ticks.x = element_blank())
save_all(p4, "Figure4_positive_rate", 160, 88)

# ---------------- Figure 5: age subgroup ----------------
d4 <- read.csv("fig4_age_v2.csv")
d4$outcome <- factor(d4$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d4$age <- factor(d4$age, levels = c("18-40", "41-60", "61-80"))
d4$series <- factor(d4$series, levels = c("Observed", "qwen", "muse"), labels = c("Observed", "Qwen4-35B", "Muse-30B"))
p5 <- ggplot(d4, aes(x = age, y = rate * 100, colour = series, group = series, linetype = series)) +
  geom_line(linewidth = 0.6) +
  geom_point(aes(shape = series), size = 1.7, stroke = 0.3) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = c("Observed" = GREY, "Qwen4-35B" = BRICK, "Muse-30B" = SAGE)) +
  scale_linetype_manual(values = c("Observed" = "22", "Qwen4-35B" = "solid", "Muse-30B" = "solid")) +
  scale_shape_manual(values = c("Observed" = 1, "Qwen4-35B" = 16, "Muse-30B" = 17)) +
  scale_y_continuous(limits = c(0, 100), breaks = c(0, 25, 50, 75, 100)) +
  labs(x = "Age group (years)", y = "Classified positive (%)") +
  theme_premium() +
  theme(panel.grid.major.x = element_line(linewidth = 0.22, colour = "grey92"),
        panel.grid.major.y = element_line(linewidth = 0.22, colour = "grey92"))
save_all(p5, "Figure5_age_subgroup", 183, 80)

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
dca_col <- c("Logistic" = NAVY, "Qwen4 raw" = BRICK, "Qwen4 Platt" = AMBER, "Muse-30B" = SAGE, "Treat all" = "grey65", "Treat none" = "grey20")
p6 <- ggplot(long, aes(x = threshold, y = nb, colour = model, linetype = model)) +
  geom_hline(yintercept = 0, linewidth = 0.3, colour = "grey55") +
  geom_line(linewidth = 0.5) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = dca_col) +
  scale_linetype_manual(values = c("Logistic" = "solid", "Qwen4 raw" = "solid", "Qwen4 Platt" = "22", "Muse-30B" = "solid", "Treat all" = "13", "Treat none" = "solid")) +
  guides(colour = guide_legend(nrow = 1), linetype = guide_legend(nrow = 1)) +
  scale_x_continuous(breaks = c(0.1, 0.2, 0.3, 0.4, 0.5, 0.6), expand = expansion(mult = c(0.02, 0.02))) +
  coord_cartesian(ylim = c(-0.05, 0.55)) +
  labs(x = "Threshold probability", y = "Net benefit") +
  theme_premium() +
  theme(legend.text = element_text(size = 7.2),
        panel.grid.major.x = element_line(linewidth = 0.22, colour = "grey92"),
        panel.grid.major.y = element_line(linewidth = 0.22, colour = "grey92"))
save_all(p6, "Figure6_decision_curve", 183, 92)

# ---------------- Figure 7: subgroup forest (sex + education) ----------------
d7 <- read.csv("v2_fairness.csv")
d7 <- d7[d7$variable %in% c("sex", "edu3"), ]
d7$outcome <- factor(d7$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d7$level <- factor(d7$level, levels = c("Male", "Female", "<High school", "High school", "Some college+"))
d7$model <- factor(d7$model, levels = c("qwen", "muse"), labels = c("Qwen4-35B", "Muse-30B"))
p7 <- ggplot(d7, aes(x = bacc, y = level, colour = model)) +
  geom_vline(xintercept = 0.5, linetype = "22", linewidth = 0.35, colour = "grey55") +
  geom_errorbar(aes(xmin = bacc_lo, xmax = bacc_hi), width = 0, linewidth = 0.45, orientation = "y",
                position = position_dodge(width = 0.45)) +
  geom_point(size = 1.6, position = position_dodge(width = 0.45), stroke = 0) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_colour_manual(values = c("Qwen4-35B" = BRICK, "Muse-30B" = SAGE)) +
  scale_x_continuous(limits = c(0.28, 1.0), breaks = c(0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)) +
  labs(x = "Balanced accuracy (95% CI)", y = NULL) +
  theme_premium() +
  theme(panel.grid.major.x = element_line(linewidth = 0.22, colour = "grey92"),
        panel.grid.major.y = element_line(linewidth = 0.22, colour = "grey92"),
        axis.line.y = element_blank(), axis.ticks.y = element_blank())
save_all(p7, "Figure7_subgroup_forest", 183, 105)

cat("figures v4 done\n")
