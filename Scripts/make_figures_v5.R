suppressPackageStartupMessages({
  library(ggplot2)
  library(patchwork)
  library(scales)
})

setwd("C:/Users/Administrator/Documents/deepseek-harness/default-workspace/nhanes_fairness")
outdir <- "figures_v5"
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
  ggsave(file.path(outdir, paste0(name, ".tiff")), p, device = "tiff", width = w, height = h, units = "mm", dpi = 600, compression = "lzw", type = "cairo")
  ggsave(file.path(outdir, paste0(name, "_preview.png")), p, device = "png", width = w, height = h, units = "mm", dpi = 220, type = "cairo")
  ggsave(file.path(outdir, paste0(name, "_600dpi.png")), p, device = "png", width = w, height = h, units = "mm", dpi = 600, type = "cairo")
}

# ---------------- Figure 1: AUC across the three evaluation settings ----------------
test <- read.csv("fig1_auc_v2.csv")
test$model[test$model == "Muse-30B reasoning"] <- "Muse-30B"
test$setting <- "A  Test set (n = 300)"
fs <- read.csv("v2_fullsample_summary.csv")
fsl <- fs[fs$model %in% c("Logistic", "Qwen4-35B"), c("outcome", "model", "auc", "auc_lo", "auc_hi")]
fsm <- read.csv("v3_fullsample_muse_summary.csv")
fsm$model <- "Muse-30B"
fsl <- rbind(fsl, fsm[, c("outcome", "model", "auc", "auc_lo", "auc_hi")])
fsl$setting <- "B  Full sample"
fsl$model <- ifelse(fsl$model == "Qwen4-35B", "Qwen4-35B", ifelse(fsl$model == "Muse-30B", "Muse-30B", "Logistic"))

extq <- read.csv("external_2017_qwen_summary.csv")
extm <- read.csv("external_2017_muse_summary.csv")
extt <- read.csv("external_2017_traditional.csv")
extci <- read.csv("external_2017_traditional_ci.csv")
extl <- extci[extci$model == "Logistic", c("outcome", "auc", "auc_lo", "auc_hi")]
# external CIs from the DeLong/bootstrap summary files
exd <- read.csv("external_2017_delong.csv")
extq$model <- "Qwen4-35B"
extm$model <- "Muse-30B"
ext <- rbind(
  data.frame(outcome = extl$outcome, model = "Logistic", auc = extl$auc, auc_lo = extl$auc_lo, auc_hi = extl$auc_hi),
  extq[, c("outcome", "model", "auc", "auc_lo", "auc_hi")],
  extm[, c("outcome", "model", "auc", "auc_lo", "auc_hi")]
)
ext$setting <- "C  External (2017-2018)"

d1 <- rbind(
  data.frame(outcome = test$outcome, model = test$model, auc = test$auc, auc_lo = test$lo, auc_hi = test$hi, setting = test$setting),
  data.frame(outcome = fsl$outcome, model = fsl$model, auc = fsl$auc, auc_lo = fsl$auc_lo, auc_hi = fsl$auc_hi, setting = fsl$setting),
  ext
)
d1$setting <- factor(d1$setting, levels = c("A  Test set (n = 300)", "B  Full sample", "C  External (2017-2018)"))
d1$outcome <- factor(d1$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d1$model <- factor(d1$model, levels = c("Muse-30B", "Qwen4-35B", "Logistic"))
d1 <- d1[!is.na(d1$auc), ]
d1$has_ci <- !is.na(d1$auc_lo)

p1 <- ggplot(d1, aes(x = auc, y = model, colour = model)) +
  geom_errorbar(aes(xmin = auc_lo, xmax = auc_hi), width = 0.24, linewidth = 0.55, orientation = "y", na.rm = TRUE) +
  geom_point(aes(fill = model), shape = 21, size = 1.9, stroke = 0.45, colour = "white", na.rm = TRUE) +
  geom_text(aes(x = ifelse(is.na(auc_hi), auc, auc_hi), label = sprintf("%.3f", auc)),
            hjust = -0.28, vjust = 0.35, size = 2.35, family = FONT, show.legend = FALSE) +
  facet_grid(setting ~ outcome) +
  scale_colour_manual(values = mod_col, guide = "none") +
  scale_fill_manual(values = mod_col, guide = "none") +
  scale_x_continuous(limits = c(0.35, 0.97), breaks = c(0.4, 0.5, 0.6, 0.7, 0.8, 0.9),
                     expand = expansion(mult = c(0.01, 0.01))) +
  labs(x = "AUC (95% CI)", y = NULL) +
  theme_premium() +
  theme(panel.grid.major.y = element_blank(),
        axis.line.y = element_blank(),
        axis.ticks.y = element_blank(),
        strip.text.y = element_text(angle = 0, hjust = 0, size = 8.5))
save_all(p1, "Figure1_auc_settings", 185, 135)

# ---------------- Figure 2: calibration curves ----------------
d5 <- read.csv("fig5_calibration_v2.csv")
d5$outcome <- factor(d5$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d5$model <- factor(d5$model, levels = c("Logistic", "Qwen4 raw", "Qwen4 Platt"))
p2 <- ggplot(d5, aes(x = mean_pred, y = observed, colour = model, linetype = model)) +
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
save_all(p2, "Figure2_calibration", 183, 78)

# ---------------- Figure 3: prompt sensitivity ----------------
d2 <- read.csv("fig2_prompt_v2.csv")
d2$outcome <- factor(d2$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
d2$prompt <- factor(d2$prompt, levels = c("basic", "criteria", "fewshot"), labels = c("Basic", "Definition", "Few-shot"))
long2 <- rbind(
  data.frame(outcome = d2$outcome, prompt = d2$prompt, panel = "A  AUC", value = d2$auc),
  data.frame(outcome = d2$outcome, prompt = d2$prompt, panel = "B  Classified positive (%)", value = d2$yes_rate * 100)
)
long2$panel <- factor(long2$panel, levels = c("A  AUC", "B  Classified positive (%)"))
obs2 <- data.frame(outcome = factor(c("Hypertension", "Diabetes", "Depression"), levels = out_lab),
                   yint = c(55.0, 16.3, 12.7),
                   panel = factor("B  Classified positive (%)", levels = c("A  AUC", "B  Classified positive (%)")))
p3a <- ggplot(long2[long2$panel == "A  AUC", ], aes(x = prompt, y = value, colour = outcome, group = outcome)) +
  geom_line(linewidth = 0.6) +
  geom_point(size = 1.9) +
  scale_colour_manual(values = out_col_lab) +
  scale_y_continuous(expand = expansion(mult = c(0.08, 0.10))) +
  labs(x = NULL, y = "AUC", title = "A  AUC") +
  theme_premium() +
  theme(plot.title = element_text(face = "bold", size = 9.5, hjust = 0),
        panel.grid.major.y = element_line(linewidth = 0.22, colour = "grey92"))
p3b <- ggplot(long2[long2$panel == "B  Classified positive (%)", ], aes(x = prompt, y = value, colour = outcome, group = outcome)) +
  geom_hline(data = obs2, aes(yintercept = yint, colour = outcome), linetype = "22", linewidth = 0.35, alpha = 0.55) +
  geom_line(linewidth = 0.6) +
  geom_point(size = 1.9) +
  scale_colour_manual(values = out_col_lab) +
  scale_y_continuous(expand = expansion(mult = c(0.08, 0.14))) +
  labs(x = NULL, y = "Classified positive (%)", title = "B  Classified positive (%)", subtitle = "Dashed lines: observed prevalence") +
  theme_premium() +
  theme(legend.position = "none",
        plot.title = element_text(face = "bold", size = 9.5, hjust = 0),
        plot.subtitle = element_text(size = 7.5, colour = "grey35", hjust = 0),
        panel.grid.major.y = element_line(linewidth = 0.22, colour = "grey92"))
p3 <- p3a | p3b
save_all(p3, "Figure3_prompt_sensitivity", 172, 82)

# ---------------- Figure 4: learning curve ----------------
lc <- read.csv("v3_learning_curve.csv")
lc <- lc[lc$n_rep > 1, ]
lc$outcome <- factor(lc$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
q4 <- test[test$model == "Qwen4-35B", c("outcome", "auc")]
q4$outcome <- factor(q4$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)
lg <- fs[fs$model == "Logistic", c("outcome", "auc")]
lg$outcome <- factor(lg$outcome, levels = c("HTN", "DIAB", "DEPR"), labels = out_lab)

p4 <- ggplot(lc, aes(x = n, y = auc_mean)) +
  geom_hline(data = lg, aes(yintercept = auc, linetype = "Logistic, full sample"), colour = NAVY, linewidth = 0.45) +
  geom_hline(data = q4, aes(yintercept = auc, linetype = "Qwen4-35B, zero-shot"), colour = BRICK, linewidth = 0.45) +
  geom_errorbar(aes(ymin = auc_mean - auc_sd, ymax = auc_mean + auc_sd), width = 0, linewidth = 0.35, colour = NAVY, alpha = 0.55) +
  geom_line(linewidth = 0.6, colour = NAVY) +
  geom_point(size = 1.8, colour = NAVY) +
  facet_wrap(~ outcome, nrow = 1) +
  scale_x_log10(breaks = c(50, 100, 200, 300, 500, 1000, 2000), labels = c("50", "100", "200", "300", "500", "1000", "2000")) +
  scale_y_continuous(limits = c(0.60, 0.82), breaks = c(0.60, 0.65, 0.70, 0.75, 0.80)) +
  scale_linetype_manual(values = c("Logistic, full sample" = "solid", "Qwen4-35B, zero-shot" = "22")) +
  labs(x = "Labelled respondents used to train logistic regression", y = "AUC on the 300-person test set") +
  theme_premium() +
  theme(panel.grid.major.x = element_line(linewidth = 0.22, colour = "grey92"))
save_all(p4, "Figure4_learning_curve", 178, 80)

cat("figures v5 done\n")
