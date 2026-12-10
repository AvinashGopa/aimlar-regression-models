# Reference numbers for every interpretation box (R = the language of the resource persons' slides).
#   Rscript scripts/facts.R   ->  results/facts_R.json
# scripts/facts_py.py recomputes the same keys with Python (statsmodels / SciPy); scripts/check_facts.py compares them.
suppressPackageStartupMessages({
  library(lmtest); library(nortest); library(moments); library(tseries); library(car)
  library(sandwich); library(AER); library(MASS); library(nnet); library(plm); library(quantreg); library(jsonlite)
})
args <- commandArgs(trailingOnly = FALSE)
root <- normalizePath(file.path(dirname(sub("--file=", "", args[grep("--file=", args)])), ".."))
D <- function(f) read.csv(file.path(root, "data", f))
F <- list()
put <- function(k, v) F[[k]] <<- unname(v)
pv <- function(h) unname(h$p.value)
st <- function(h) unname(h$statistic)

normality_battery <- function(x, pre) {
  sw <- shapiro.test(x); ks <- suppressWarnings(ks.test(x, "pnorm", mean(x), sd(x))); li <- lillie.test(x)
  ad <- ad.test(x); jb <- jarque.bera.test(x); pe <- pearson.test(x)
  put(paste0(pre, "sw_W"), st(sw)); put(paste0(pre, "sw_p"), pv(sw))
  put(paste0(pre, "ks_D"), st(ks)); put(paste0(pre, "ks_p"), pv(ks))
  put(paste0(pre, "lil_p"), pv(li)); put(paste0(pre, "ad_A"), st(ad)); put(paste0(pre, "ad_p"), pv(ad))
  put(paste0(pre, "jb"), st(jb)); put(paste0(pre, "jb_p"), pv(jb)); put(paste0(pre, "pe_P"), st(pe)); put(paste0(pre, "pe_p"), pv(pe))
  put(paste0(pre, "skew"), skewness(x)); put(paste0(pre, "kurt"), kurtosis(x))
}

# ───────────────────────────── Part 0: normality ─────────────────────────────
n0 <- D("normality_test.csv"); w <- n0$Weight
put("Z_n", length(w)); put("Z_mean", mean(w)); put("Z_median", median(w)); put("Z_sd", sd(w))
put("Z_min", min(w)); put("Z_max", max(w))
normality_battery(w, "Z_")
g <- tapply(w, n0$Group, function(v) shapiro.test(v)$p.value)
put("Z_sw_ctrl", g[["ctrl"]]); put("Z_sw_trt1", g[["trt1"]]); put("Z_sw_trt2", g[["trt2"]])

# ───────────────────────────── Part A: simple linear regression ─────────────────────────────
s <- D("simple_linear_regression.csv"); names(s) <- c("cons", "inc")
x <- s$inc - mean(s$inc); y <- s$cons - mean(s$cons)
put("A_n", nrow(s)); put("A_xbar", mean(s$inc)); put("A_ybar", mean(s$cons))
put("A_sxy", sum(x * y)); put("A_sxx", sum(x^2))
m <- lm(cons ~ inc, data = s); sm <- summary(m); cf <- sm$coefficients
put("A_b1", cf[1, 1]); put("A_b2", cf[2, 1]); put("A_se1", cf[1, 2]); put("A_se2", cf[2, 2])
put("A_t1", cf[1, 3]); put("A_t2", cf[2, 3]); put("A_p1", cf[1, 4]); put("A_p2", cf[2, 4])
put("A_r2", sm$r.squared); put("A_adjr2", sm$adj.r.squared); put("A_sigma", sm$sigma)
put("A_F", sm$fstatistic[[1]]); put("A_r", cor(s$cons, s$inc))
av <- anova(m); put("A_ESS", av[1, 2]); put("A_RSS", av[2, 2]); put("A_TSS", sum(av[, 2]))
ci <- confint(m); put("A_ci2_lo", ci[2, 1]); put("A_ci2_hi", ci[2, 2]); put("A_ci1_lo", ci[1, 1]); put("A_ci1_hi", ci[1, 2])
nd <- data.frame(inc = c(150, 250, 300))
pc <- predict(m, nd, interval = "confidence"); pp <- predict(m, nd, interval = "prediction")
put("A_fit150", pc[1, 1]); put("A_cl150", pc[1, 2]); put("A_cu150", pc[1, 3]); put("A_pl150", pp[1, 2]); put("A_pu150", pp[1, 3])
put("A_fit300", pc[3, 1]); put("A_pl300", pp[3, 2]); put("A_pu300", pp[3, 3])
e <- resid(m)
put("A_mean_e", mean(e)); put("A_cor_xe", cor(s$inc, e))
re <- resettest(m, power = 2:3); put("A_reset_F", st(re)); put("A_reset_p", pv(re))
bpk <- bptest(m); bpo <- bptest(m, studentize = FALSE); gq <- gqtest(m, order.by = ~inc, fraction = 0.2, data = s)
put("A_bp_p", pv(bpk)); put("A_bp", st(bpk)); put("A_bpo_p", pv(bpo)); put("A_gq", st(gq)); put("A_gq_p", pv(gq))
wh <- bptest(m, ~ inc + I(inc^2), data = s); put("A_white", st(wh)); put("A_white_p", pv(wh))
rbA <- coeftest(m, vcov = vcovHC(m, type = "HC1")); put("A_rob_se2", rbA[2, 2]); put("A_rob_t2", rbA[2, 3]); put("A_rob_p2", rbA[2, 4])
put("A_rob_se1", rbA[1, 2]); put("A_rob_p1", rbA[1, 4])
dw <- dwtest(m, alternative = "two.sided"); bg <- bgtest(m, order = 1)
put("A_dw", st(dw)); put("A_dw_p", pv(dw)); put("A_bg", st(bg)); put("A_bg_p", pv(bg))
normality_battery(e, "A_e_")
cook <- cooks.distance(m); put("A_cook_max", max(cook)); put("A_cook_which", which.max(cook)); put("A_cook_n4", sum(cook > 4 / nrow(s)))
hv <- hatvalues(m); put("A_hat_n", sum(hv > 2 * 2 / nrow(s)))
rs <- rstudent(m); put("A_rstud_max", max(abs(rs))); put("A_rstud_n", sum(abs(rs) > 2))
ot <- outlierTest(m); put("A_bonf_p", unname(ot$bonf.p[1]))
put("A_varX", var(s$inc))
ff <- list(linlin = lm(cons ~ inc, s), loglog = lm(log(cons) ~ log(inc), s), loglin = lm(log(cons) ~ inc, s),
           linlog = lm(cons ~ log(inc), s), recip = lm(cons ~ I(1 / inc), s))
X <- mean(s$inc); Y <- mean(s$cons)
el <- list(linlin = coef(ff$linlin)[[2]] * X / Y, loglog = coef(ff$loglog)[[2]], loglin = coef(ff$loglin)[[2]] * X,
        linlog = coef(ff$linlog)[[2]] / Y, recip = -coef(ff$recip)[[2]] / (X * Y))
for (k in names(ff)) { put(paste0("A_ff_", k, "_b"), coef(ff[[k]])[2]); put(paste0("A_ff_", k, "_r2"), summary(ff[[k]])$r.squared)
  put(paste0("A_ff_", k, "_el"), el[[k]]) }
sv <- D("autocorrelation_data.csv"); msv <- summary(lm(Savings ~ Income, sv))
put("A_sav_b1", msv$coefficients[1, 1]); put("A_sav_b2", msv$coefficients[2, 1]); put("A_sav_p2", msv$coefficients[2, 4]); put("A_sav_r2", msv$r.squared)

# ───────────────────────────── Part B: multiple linear regression ─────────────────────────────
d <- D("multiple_linear_regression.csv"); names(d) <- c("obs", "GNP", "Housing", "Unemp", "Prime", "Lines", "Sales")
mb <- lm(Sales ~ GNP + Housing + Unemp + Prime + Lines, data = d); sb <- summary(mb); cb <- sb$coefficients
put("B_n", nrow(d)); put("B_k", length(coef(mb)))
for (v in rownames(cb)) { k <- if (v == "(Intercept)") "Int" else v
  put(paste0("B_b_", k), cb[v, 1]); put(paste0("B_se_", k), cb[v, 2]); put(paste0("B_t_", k), cb[v, 3]); put(paste0("B_p_", k), cb[v, 4]) }
put("B_r2", sb$r.squared); put("B_adjr2", sb$adj.r.squared); put("B_sigma", sb$sigma)
put("B_F", sb$fstatistic[[1]]); put("B_Fp", pf(sb$fstatistic[1], sb$fstatistic[2], sb$fstatistic[3], lower.tail = FALSE))
Xm <- model.matrix(mb); bmat <- solve(t(Xm) %*% Xm) %*% t(Xm) %*% d$Sales; put("B_matdiff", max(abs(bmat - coef(mb))))
put("B_cor_Prime_GNP", cor(d$Prime, d$GNP)); put("B_cor_Prime_Lines", cor(d$Prime, d$Lines)); put("B_cor_Unemp_Lines", cor(d$Unemp, d$Lines))
put("B_cor_Sales_Housing", cor(d$Sales, d$Housing))
red <- lm(Sales ~ GNP + Housing + Unemp + Lines, data = d); pa <- anova(red, mb)
put("B_partialF", pa$F[2]); put("B_partialF_p", pa$`Pr(>F)`[2])
sr <- summary(red); cr <- sr$coefficients
for (v in rownames(cr)[-1]) { put(paste0("B_rb_", v), cr[v, 1]); put(paste0("B_rp_", v), cr[v, 4]) }
put("B_rb_Int", cr[1, 1]); put("B_r_adjr2", sr$adj.r.squared); put("B_r_r2", sr$r.squared); put("B_r_sigma", sr$sigma)
put("B_aic_full", AIC(mb)); put("B_aic_red", AIC(red))
stp <- step(mb, trace = 0); put("B_step_vars", paste(attr(terms(stp), "term.labels"), collapse = ", "))
vf <- vif(mb); for (v in names(vf)) { put(paste0("B_vif_", v), vf[[v]]); put(paste0("B_tol_", v), 1 / vf[[v]]) }
Z <- sweep(Xm, 2, sqrt(colSums(Xm^2)), "/"); ev <- eigen(crossprod(Z))$values
put("B_ci_max", sqrt(max(ev) / min(ev))); put("B_kappa", max(ev) / min(ev))
vr <- vif(red); put("B_rvif_max", max(vr)); put("B_rvif_maxname", names(which.max(vr)))
aux <- summary(lm(Prime ~ GNP + Housing + Unemp + Lines, d)); put("B_aux_r2_Prime", aux$r.squared)
eb <- resid(mb)
put("B_reset_p", pv(resettest(mb, power = 2:3))); put("B_reset_F", st(resettest(mb, power = 2:3)))
put("B_bp", st(bptest(mb))); put("B_bp_p", pv(bptest(mb))); put("B_bpo_p", pv(bptest(mb, studentize = FALSE)))
dwb <- dwtest(mb, alternative = "two.sided"); put("B_dw", st(dwb)); put("B_4md", 4 - st(dwb)); put("B_dw_p", pv(dwb))
bgb <- bgtest(mb, order = 1); put("B_bg", st(bgb)); put("B_bg_p", pv(bgb))
normality_battery(eb, "B_e_")
ck <- cooks.distance(mb); put("B_cook_max", max(ck)); put("B_cook_which", which.max(ck)); put("B_cook_n1", sum(ck > 1)); put("B_cook_n4", sum(ck > 4 / nrow(d)))
hb <- hatvalues(mb); put("B_hat_n", sum(hb > 2 * 6 / nrow(d))); put("B_hat_max", max(hb)); put("B_hat_which", which.max(hb))
put("B_rstud_max", max(abs(rstudent(mb)))); put("B_rstud_which", which.max(abs(rstudent(mb)))); put("B_bonf_p", unname(outlierTest(mb)$bonf.p[1]))
loo <- function(fm) { e <- sapply(seq_len(nrow(d)), function(i) d$Sales[i] - predict(lm(fm, d[-i, ]), d[i, ])); e }
lf <- loo(Sales ~ GNP + Housing + Unemp + Prime + Lines); lr <- loo(Sales ~ GNP + Housing + Unemp + Lines)
put("B_loo_rmse_full", sqrt(mean(lf^2))); put("B_loo_rmse_red", sqrt(mean(lr^2)))
put("B_loo_mape_full", 100 * mean(abs(lf / d$Sales))); put("B_loo_mape_red", 100 * mean(abs(lr / d$Sales)))
put("B_insample_rmse_full", sqrt(mean(eb^2)))
new <- data.frame(GNP = 1550, Housing = 1500, Unemp = 7, Lines = 2)
pr <- predict(red, new, interval = "prediction"); pcn <- predict(red, new, interval = "confidence")
put("B_new_fit", pr[1, 1]); put("B_new_pl", pr[1, 2]); put("B_new_pu", pr[1, 3]); put("B_new_cl", pcn[1, 2]); put("B_new_cu", pcn[1, 3])
put("B_mean_sales", mean(d$Sales))
# standardised regression
sd0 <- D("standardised_regression.csv"); names(sd0) <- c("Land", "Labour", "Fert", "Seed", "Irr", "Yield")
ms <- lm(Yield ~ Land + Labour + Fert + Seed + Irr, sd0); ss <- summary(ms)
mz <- lm(scale(Yield) ~ scale(Land) + scale(Labour) + scale(Fert) + scale(Seed) + scale(Irr), sd0)
bz <- coef(mz)[-1]; names(bz) <- c("Land", "Labour", "Fert", "Seed", "Irr")
for (v in names(bz)) { put(paste0("B_z_", v), bz[[v]]); put(paste0("B_s_b_", v), coef(ms)[[v]]); put(paste0("B_s_p_", v), ss$coefficients[v, 4]) }
put("B_z_int", coef(mz)[[1]]); put("B_s_r2", ss$r.squared); put("B_s_n", nrow(sd0))
put("B_z_check", coef(ms)[["Fert"]] * sd(sd0$Fert) / sd(sd0$Yield))
vs <- vif(ms); for (v in names(vs)) put(paste0("B_s_vif_", v), vs[[v]])
put("B_s_cor_Labour_Yield", cor(sd0$Labour, sd0$Yield)); put("B_s_cor_Irr_Yield", cor(sd0$Irr, sd0$Yield))
# dummy variables
di <- D("dummy_intercept.csv"); mi <- summary(lm(Y ~ D + X, di))$coefficients
put("B_di_b1", mi[1, 1]); put("B_di_b2", mi[2, 1]); put("B_di_b3", mi[3, 1]); put("B_di_p2", mi[2, 4]); put("B_di_p3", mi[3, 4])
put("B_di_n", nrow(di)); put("B_di_n1", sum(di$D == 1)); put("B_di_r2", summary(lm(Y ~ D + X, di))$r.squared)
ds <- D("dummy_slope.csv"); msl <- summary(lm(Y ~ X + DX, ds))$coefficients
put("B_ds_b1", msl[1, 1]); put("B_ds_b2", msl[2, 1]); put("B_ds_b3", msl[3, 1]); put("B_ds_p1", msl[1, 4]); put("B_ds_p3", msl[3, 4])
put("B_ds_r2", summary(lm(Y ~ X + DX, ds))$r.squared); put("B_ds_r2_int", summary(lm(Y ~ D + X, ds))$r.squared)
mboth <- summary(lm(Y ~ D * X, ds))$coefficients
put("B_both_pD", mboth["D", 4]); put("B_both_pDX", mboth["D:X", 4]); put("B_both_bD", mboth["D", 1]); put("B_both_bDX", mboth["D:X", 1])
fa <- D("farm_adoption.csv"); ad <- subset(fa, ADOPT == 1)
mint <- summary(lm(AREA ~ EXT * CREDIT + LAND, ad)); cI <- mint$coefficients
put("B_int_n", nrow(ad))
for (v in c("(Intercept)", "EXT", "CREDIT", "LAND", "EXT:CREDIT")) { k <- gsub("[():]", "", v)
  put(paste0("B_int_b_", k), cI[v, 1]); put(paste0("B_int_p_", k), cI[v, 4]) }

# ───────────────────────────── Part C: violations ─────────────────────────────
h <- D("heteroscedasticity_test.csv"); names(h) <- c("gr", "water")
mh <- lm(gr ~ water, data = h); eh <- resid(mh); put("C_h_n", nrow(h))
put("C_h_b1", coef(mh)[[1]]); put("C_h_b2", coef(mh)[[2]]); put("C_h_se2", summary(mh)$coefficients[2, 2]); put("C_h_r2", summary(mh)$r.squared)
pk <- summary(lm(log(eh^2) ~ log(water), h))$coefficients; put("C_park_b", pk[2, 1]); put("C_park_t", pk[2, 3]); put("C_park_p", pk[2, 4])
gl <- list(x = lm(abs(eh) ~ water, h), sqrt = lm(abs(eh) ~ sqrt(water), h), inv = lm(abs(eh) ~ I(1 / water), h), invsqrt = lm(abs(eh) ~ I(1 / sqrt(water)), h))
for (k in names(gl)) { cg <- summary(gl[[k]])$coefficients; put(paste0("C_gl_", k, "_b"), cg[2, 1]); put(paste0("C_gl_", k, "_t"), cg[2, 3])
  put(paste0("C_gl_", k, "_p"), cg[2, 4]); put(paste0("C_gl_", k, "_r2"), summary(gl[[k]])$r.squared) }
put("C_gl_wrong_ncoef", length(coef(lm(abs(eh) ~ (1 / water), h))))
sp <- suppressWarnings(cor.test(abs(eh), h$water, method = "spearman")); rho <- unname(sp$estimate)
put("C_sp_rho", rho); put("C_sp_p", pv(sp)); put("C_sp_t", rho * sqrt(nrow(h) - 2) / sqrt(1 - rho^2)); put("C_sp_tcrit", qt(0.975, nrow(h) - 2))
put("C_sp_tcrit_slide", qt(0.05, nrow(h) - 2))
gqh <- gqtest(mh, order.by = ~water, fraction = 0.2, data = h); put("C_gq", st(gqh)); put("C_gq_p", pv(gqh)); put("C_gq_df", unname(gqh$parameter[1]))
bpo <- bptest(mh, studentize = FALSE); bpk <- bptest(mh)
put("C_bpg", st(bpo)); put("C_bpg_p", pv(bpo)); put("C_bpk", st(bpk)); put("C_bpk_p", pv(bpk))
wt <- bptest(mh, ~ water + I(water^2), data = h); put("C_white", st(wt)); put("C_white_p", pv(wt))
rob <- coeftest(mh, vcov = vcovHC(mh, type = "HC1")); put("C_rob_se2", rob[2, 2]); put("C_rob_t2", rob[2, 3])
mw <- lm(gr ~ water, data = h, weights = 1 / water^2); put("C_wls_b2", coef(mw)[[2]]); put("C_wls_se2", summary(mw)$coefficients[2, 2])
put("C_wls_bp_p", pv(bptest(lm(I(gr / water) ~ I(1 / water), h))))
ml <- lm(log(gr) ~ log(water), h); put("C_log_b2", coef(ml)[[2]]); put("C_log_bp_p", pv(bptest(ml))); put("C_log_r2", summary(ml)$r.squared)
# multicollinearity
mc <- D("multicollinearity_data.csv"); names(mc) <- c("state", "output", "labour", "capital")
mm <- lm(output ~ capital + labour, data = mc); smm <- summary(mm)
put("C_m_n", nrow(mc)); put("C_m_r2", smm$r.squared); put("C_m_bK", coef(mm)[["capital"]]); put("C_m_bL", coef(mm)[["labour"]])
put("C_m_tK", smm$coefficients["capital", 3]); put("C_m_tL", smm$coefficients["labour", 3])
put("C_m_r", cor(mc$labour, mc$capital)); v <- vif(mm); put("C_m_vif", v[[1]]); put("C_m_tol", 1 / v[[1]])
Zc <- model.matrix(mm); Zc <- sweep(Zc, 2, sqrt(colSums(Zc^2)), "/"); evc <- eigen(crossprod(Zc))$values
put("C_m_ev1", evc[1]); put("C_m_ev2", evc[2]); put("C_m_ev3", evc[3]); put("C_m_ci2", sqrt(evc[1] / evc[2])); put("C_m_ci3", sqrt(evc[1] / evc[3]))
put("C_m_k", evc[1] / evc[3]); put("C_m_aux_r2", summary(lm(capital ~ labour, mc))$r.squared)
put("C_m_sefactor", sqrt(v[[1]]))
mcd <- lm(log(output) ~ log(labour) + log(capital), mc); put("C_cd_bL", coef(mcd)[[2]]); put("C_cd_bK", coef(mcd)[[3]]); put("C_cd_r2", summary(mcd)$r.squared)
put("C_cd_rts", coef(mcd)[[2]] + coef(mcd)[[3]]); put("C_cd_vif", vif(mcd)[[1]])
rts <- linearHypothesis(mcd, "log(labour) + log(capital) = 1"); put("C_cd_rts_p", rts$`Pr(>F)`[2])
crs <- summary(lm(log(output / labour) ~ log(capital / labour), mc)); put("C_crs_b", crs$coefficients[2, 1]); put("C_crs_p", crs$coefficients[2, 4]); put("C_crs_r2", crs$r.squared)
# autocorrelation
a <- D("autocorrelation_data.csv"); names(a) <- c("Y", "S", "I"); ac <- lm(S ~ I, data = a); ea <- resid(ac)
put("C_a_n", nrow(a)); put("C_a_y0", min(a$Y)); put("C_a_y1", max(a$Y))
rt <- runs.test(factor(ea > 0)); put("C_runs_z", st(rt)); put("C_runs_p", pv(rt))
put("C_runs_n", 1 + sum(diff(sign(ea)) != 0))
dwa <- dwtest(ac); put("C_dw", st(dwa)); put("C_dw_p", pv(dwa)); put("C_rho_dw", 1 - st(dwa) / 2)
put("C_rho_e", unname(coef(lm(ea[-1] ~ 0 + ea[-length(ea)]))))
bg1 <- bgtest(ac, order = 1); bg2 <- bgtest(ac, order = 2); put("C_bg1", st(bg1)); put("C_bg1_p", pv(bg1)); put("C_bg2", st(bg2)); put("C_bg2_p", pv(bg2))
lb <- Box.test(ea, lag = 4, type = "Ljung-Box"); bpx <- Box.test(ea, lag = 4, type = "Box-Pierce")
put("C_lb", st(lb)); put("C_lb_p", pv(lb)); put("C_bpx", st(bpx)); put("C_bpx_p", pv(bpx))
acv <- acf(ea, plot = FALSE, lag.max = 15)$acf[-1]; for (i in 1:15) put(paste0("C_acf", i), acv[i]); put("C_acf_lim", 1.96 / sqrt(nrow(a)))
nw <- coeftest(ac, vcov = NeweyWest(ac, lag = 3, prewhite = FALSE)); put("C_nw_se2", nw[2, 2]); put("C_nw_p2", nw[2, 4]); put("C_ols_se2", summary(ac)$coefficients[2, 2])
r <- 1 - st(dwa) / 2; ys <- a$S[-1] - r * a$S[-nrow(a)]; xs <- a$I[-1] - r * a$I[-nrow(a)]
co <- lm(ys ~ xs); put("C_co_b2", coef(co)[[2]]); put("C_co_p2", summary(co)$coefficients[2, 4]); put("C_co_dw", st(dwtest(co)))
put("C_co_b1", coef(co)[[1]] / (1 - r))
fd <- lm(diff(a$S) ~ diff(a$I)); put("C_fd_b2", coef(fd)[[2]]); put("C_fd_p2", summary(fd)$coefficients[2, 4]); put("C_fd_dw", st(dwtest(fd)))

# ───────────────────────────── Part D: other regression types ─────────────────────────────
for (tau in c(0.1, 0.5, 0.9)) { q <- rq(gr ~ water, tau = tau, data = h); put(sprintf("D_q%02d_b2", round(100 * tau)), coef(q)[[2]]) }
put("D_ols_b2", coef(mh)[[2]])
fml <- ADOPT ~ EDU + LAND + EXT + CREDIT + AGE
lg <- glm(fml, family = binomial("logit"), data = fa); slg <- summary(lg)$coefficients
pb <- glm(fml, family = binomial("probit"), data = fa); spb <- summary(pb)$coefficients
put("D_n", nrow(fa)); put("D_adopt_rate", mean(fa$ADOPT)); put("D_n_adopt", sum(fa$ADOPT))
for (v in rownames(slg)) { k <- if (v == "(Intercept)") "Int" else v
  put(paste0("D_lg_b_", k), slg[v, 1]); put(paste0("D_lg_p_", k), slg[v, 4]); put(paste0("D_lg_or_", k), exp(slg[v, 1]))
  put(paste0("D_pb_b_", k), spb[v, 1]); put(paste0("D_pb_p_", k), spb[v, 4]); put(paste0("D_ratio_", k), slg[v, 1] / spb[v, 1]) }
put("D_lg_ll", as.numeric(logLik(lg))); put("D_pb_ll", as.numeric(logLik(pb)))
l0 <- glm(ADOPT ~ 1, family = binomial, data = fa); put("D_ll0", as.numeric(logLik(l0)))
put("D_lr", 2 * (as.numeric(logLik(lg)) - as.numeric(logLik(l0)))); put("D_lr_p", pchisq(2 * (as.numeric(logLik(lg)) - as.numeric(logLik(l0))), 5, lower.tail = FALSE))
put("D_mcf", 1 - as.numeric(logLik(lg)) / as.numeric(logLik(l0))); put("D_mcf_pb", 1 - as.numeric(logLik(pb)) / as.numeric(logLik(l0)))
put("D_aic_lg", AIC(lg)); put("D_aic_pb", AIC(pb))
tab <- table(fitted(lg) > 0.5, fa$ADOPT); put("D_correct", 100 * sum(diag(tab)) / nrow(fa))
put("D_tp", tab["TRUE", "1"]); put("D_tn", tab["FALSE", "0"]); put("D_fp", tab["TRUE", "0"]); put("D_fn", tab["FALSE", "1"])
xb <- colMeans(model.matrix(lg)); pbar <- plogis(sum(xb * coef(lg)))
put("D_p_at_mean", pbar); for (v in names(coef(lg))[-1]) put(paste0("D_me_lg_", v), coef(lg)[[v]] * pbar * (1 - pbar))
for (v in names(coef(lg))[-1]) put(paste0("D_ame_lg_", v), mean(dlogis(predict(lg, type = "link"))) * coef(lg)[[v]])
zb <- sum(xb * coef(pb)); for (v in names(coef(pb))[-1]) put(paste0("D_me_pb_", v), dnorm(zb) * coef(pb)[[v]])
tb <- tobit(AREA ~ EDU + LAND + EXT + CREDIT + AGE, left = 0, data = fa); stb <- summary(tb)$coefficients
for (v in c("(Intercept)", "EDU", "LAND", "EXT", "CREDIT", "AGE")) { k <- if (v == "(Intercept)") "Int" else v
  put(paste0("D_tb_b_", k), stb[v, 1]); put(paste0("D_tb_p_", k), stb[v, 4]) }
put("D_tb_sigma", tb$scale); put("D_tb_ll", as.numeric(logLik(tb))); put("D_n_cens", sum(fa$AREA == 0))
ol <- lm(AREA ~ EDU + LAND + EXT + CREDIT + AGE, fa); put("D_ols_LAND", coef(ol)[["LAND"]]); put("D_ols_EXT", coef(ol)[["EXT"]])
xbt <- sum(colMeans(model.matrix(ol)) * coef(tb)); put("D_tb_Phi", pnorm(xbt / tb$scale))
put("D_tb_me_LAND", coef(tb)[["LAND"]] * pnorm(xbt / tb$scale)); put("D_tb_me_EXT", coef(tb)[["EXT"]] * pnorm(xbt / tb$scale))
# ordinal + multinomial
o <- D("ordinal_regression.csv")
o$Y <- factor(o$Adoption_Intensity, levels = 1:4, labels = c("Very low", "Low", "High", "Very high"), ordered = TRUE)
fo <- Y ~ Education_Years + Family_Size + Association_Membership + Permanent_Farm_Workers + Farm_Location + Investment_Count + Productive_Area_ha
po <- polr(fo, data = o, Hess = TRUE); cto <- coef(summary(po)); pz <- 2 * pnorm(-abs(cto[, "t value"]))
put("D_o_n", nrow(o)); put("D_o_each", min(table(o$Y)))
for (v in rownames(cto)) { k <- gsub("[^A-Za-z]", "", v); put(paste0("D_o_b_", k), cto[v, 1]); put(paste0("D_o_p_", k), pz[[v]])
  if (!grepl("\\|", v)) put(paste0("D_o_or_", k), exp(cto[v, 1])) }
put("D_o_ll", as.numeric(logLik(po)))
po0 <- polr(Y ~ 1, data = o, Hess = TRUE); put("D_o_lr", 2 * (as.numeric(logLik(po)) - as.numeric(logLik(po0))))
put("D_o_lr_p", pchisq(2 * (as.numeric(logLik(po)) - as.numeric(logLik(po0))), 7, lower.tail = FALSE))
pr0 <- predict(po, newdata = data.frame(Education_Years = 7, Family_Size = 5, Association_Membership = 0, Permanent_Farm_Workers = 1,
  Farm_Location = 0, Investment_Count = c(0, 4), Productive_Area_ha = 2), type = "probs")
put("D_o_pr_inv0_vh", pr0[1, "Very high"]); put("D_o_pr_inv4_vh", pr0[2, "Very high"]); put("D_o_pr_inv0_vl", pr0[1, "Very low"]); put("D_o_pr_inv4_vl", pr0[2, "Very low"])
for (j in 1:3) { bj <- glm(update(fo, I(as.integer(Y) > j) ~ .), family = binomial, data = o)
  put(paste0("D_po_cut", j, "_inv"), coef(bj)[["Investment_Count"]]); put(paste0("D_po_cut", j, "_area"), coef(bj)[["Productive_Area_ha"]]) }
on <- o; on$Y <- relevel(factor(as.character(o$Y)), ref = "Very low")
mn <- multinom(Y ~ Investment_Count + Productive_Area_ha + Family_Size, data = on, trace = FALSE)
cmn <- coef(mn); semn <- summary(mn)$standard.errors
for (j in rownames(cmn)) { k <- gsub(" ", "", j); put(paste0("D_mn_b_Inv_", k), cmn[j, "Investment_Count"]); put(paste0("D_mn_rrr_Inv_", k), exp(cmn[j, "Investment_Count"]))
  put(paste0("D_mn_p_Inv_", k), 2 * pnorm(-abs(cmn[j, "Investment_Count"] / semn[j, "Investment_Count"]))) }
put("D_mn_aic", AIC(mn)); put("D_mn_npar", length(cmn))
po3 <- polr(Y ~ Investment_Count + Productive_Area_ha + Family_Size, data = o, Hess = TRUE); put("D_po3_aic", AIC(po3))
# panel
p <- D("panel_data.csv"); pd <- pdata.frame(p, index = c("state", "year"))
fp <- net_farm_income_rs_ha ~ irrigated_area_pct + agricultural_credit_rs_ha + farm_mechanization_index + crop_price_index
fe <- plm(fp, pd, model = "within"); re <- plm(fp, pd, model = "random"); pool <- plm(fp, pd, model = "pooling")
put("D_p_N", length(unique(p$state))); put("D_p_T", length(unique(p$year))); put("D_p_NT", nrow(p))
nm <- c(irrigated_area_pct = "irr", agricultural_credit_rs_ha = "cred", farm_mechanization_index = "mech", crop_price_index = "price")
for (v in names(nm)) { for (mdl in c("pool", "fe", "re")) { cc <- summary(get(mdl))$coefficients
  put(paste0("D_", mdl, "_b_", nm[[v]]), cc[v, 1]); put(paste0("D_", mdl, "_se_", nm[[v]]), cc[v, 2]); put(paste0("D_", mdl, "_p_", nm[[v]]), cc[v, 4]) } }
ft <- pFtest(fe, pool); put("D_pF", st(ft)); put("D_pF_p", pv(ft)); put("D_pF_df1", unname(ft$parameter[1])); put("D_pF_df2", unname(ft$parameter[2]))
lm1 <- plmtest(pool, type = "bp"); put("D_pLM", st(lm1)); put("D_pLM_p", pv(lm1))
hs <- phtest(fe, re); put("D_haus", st(hs)); put("D_haus_p", pv(hs))
put("D_re_theta", unname(ercomp(re)$theta)); put("D_re_sig_u", ercomp(re)$sigma2[["id"]]); put("D_re_sig_e", ercomp(re)$sigma2[["idios"]])
put("D_pool_r2", summary(pool)$r.squared[["rsq"]]); put("D_fe_r2", summary(fe)$r.squared[["rsq"]]); put("D_re_r2", summary(re)$r.squared[["rsq"]])


# ───────────────────────────── Part E: logistic regression in depth ─────────────────────────────
## E1 · beetle dose–mortality bioassay (Bliss 1935): grouped binomial data
bt <- D("beetle_mortality.csv")
put("E_b_k", nrow(bt)); put("E_b_N", sum(bt$beetles)); put("E_b_dead", sum(bt$killed))
put("E_b_pmin", min(bt$killed / bt$beetles)); put("E_b_pmax", max(bt$killed / bt$beetles))
blink <- list(l = "logit", p = "probit", c = "cloglog")
for (k in names(blink)) {
  mb <- glm(cbind(killed, beetles - killed) ~ log10_dose, family = binomial(blink[[k]]), data = bt); cb <- summary(mb)$coefficients
  pre <- paste0("E_b", k, "_")
  put(paste0(pre, "b0"), cb[1, 1]); put(paste0(pre, "b1"), cb[2, 1]); put(paste0(pre, "se1"), cb[2, 2]); put(paste0(pre, "z1"), cb[2, 3]); put(paste0(pre, "p1"), cb[2, 4])
  put(paste0(pre, "dev"), deviance(mb)); put(paste0(pre, "dev_p"), pchisq(deviance(mb), df.residual(mb), lower.tail = FALSE))
  X2 <- sum(residuals(mb, "pearson")^2); put(paste0(pre, "X2"), X2); put(paste0(pre, "X2_p"), pchisq(X2, df.residual(mb), lower.tail = FALSE))
  put(paste0(pre, "aic"), AIC(mb)); put(paste0(pre, "df"), df.residual(mb))
  put(paste0(pre, "LR"), mb$null.deviance - deviance(mb))
  put(paste0(pre, "rmax"), max(abs(rstandard(mb, type = "pearson"))))
  ld <- MASS::dose.p(mb, p = c(0.5, 0.9)); ldv <- as.numeric(ld); lds <- as.numeric(attr(ld, "SE"))
  put(paste0(pre, "ld50"), ldv[1]); put(paste0(pre, "ld50_se"), lds[1]); put(paste0(pre, "ld90"), ldv[2])
  put(paste0(pre, "ld50_mg"), 10^ldv[1]); put(paste0(pre, "ld50_lo"), 10^(ldv[1] - 1.96 * lds[1])); put(paste0(pre, "ld50_hi"), 10^(ldv[1] + 1.96 * lds[1]))
  put(paste0(pre, "ld90_mg"), 10^ldv[2])
  assign(paste0("beetle_", k), mb)
}
put("E_bl_or01", exp(0.01 * coef(beetle_l)[[2]]))
put("E_bl_nulldev", beetle_l$null.deviance)

## E2 · rice grains (Cinar & Koklu 2019): Osmancik (1) vs Cammeo (0)
rc <- D("rice_cammeo_osmancik.csv"); rc$y <- as.integer(rc$Class == "Osmancik")
rc$area_k <- rc$Area / 1000; rc$ecc100 <- rc$Eccentricity * 100
nE <- nrow(rc); put("E_n", nE); put("E_n1", sum(rc$y)); put("E_n0", sum(1 - rc$y)); put("E_prev", mean(rc$y))
put("E_epv", min(sum(rc$y), sum(1 - rc$y)) / 2)
put("E_mean_area_1", mean(rc$Area[rc$y == 1])); put("E_mean_area_0", mean(rc$Area[rc$y == 0]))
put("E_mean_ecc_1", mean(rc$Eccentricity[rc$y == 1])); put("E_mean_ecc_0", mean(rc$Eccentricity[rc$y == 0]))
put("E_cor_area_convex", cor(rc$Area, rc$Convex_Area)); put("E_cor_area_ecc", cor(rc$Area, rc$Eccentricity))
lpm <- lm(y ~ area_k + ecc100, data = rc); fl <- fitted(lpm)
put("E_lpm_below0", sum(fl < 0)); put("E_lpm_above1", sum(fl > 1)); put("E_lpm_min", min(fl)); put("E_lpm_max", max(fl))
put("E_lpm_bp_p", pv(bptest(lpm)))
fullE <- glm(y ~ Area + Perimeter + Major_Axis_Length + Minor_Axis_Length + Eccentricity + Convex_Area + Extent, family = binomial, data = rc)
vf <- car::vif(fullE); put("E_full_vifmax", max(vf)); put("E_full_vif_area", vf[["Area"]]); put("E_full_vif_convex", vf[["Convex_Area"]])
put("E_full_aic", AIC(fullE)); put("E_full_p_major", summary(fullE)$coefficients["Major_Axis_Length", 4])
put("E_full_nsig", sum(summary(fullE)$coefficients[-1, 4] < 0.05))
mE <- glm(y ~ area_k + ecc100, family = binomial, data = rc); cE <- summary(mE)$coefficients
for (v in c("(Intercept)", "area_k", "ecc100")) { k <- c("(Intercept)" = "0", area_k = "area", ecc100 = "ecc")[[v]]
  put(paste0("E_b_", k), cE[v, 1]); put(paste0("E_se_", k), cE[v, 2]); put(paste0("E_z_", k), cE[v, 3]); put(paste0("E_p_", k), cE[v, 4])
  put(paste0("E_or_", k), exp(cE[v, 1])); put(paste0("E_or_lo_", k), exp(cE[v, 1] - qnorm(0.975) * cE[v, 2])); put(paste0("E_or_hi_", k), exp(cE[v, 1] + qnorm(0.975) * cE[v, 2])) }
put("E_pct_area", 100 * (1 - exp(cE["area_k", 1]))); put("E_pct_ecc", 100 * (1 - exp(cE["ecc100", 1])))
put("E_aic", AIC(mE)); put("E_dev", deviance(mE)); put("E_nulldev", mE$null.deviance); put("E_LR", mE$null.deviance - deviance(mE))
put("E_LR_p", pchisq(mE$null.deviance - deviance(mE), 2, lower.tail = FALSE))
ll1 <- as.numeric(logLik(mE)); ll0 <- as.numeric(logLik(glm(y ~ 1, family = binomial, data = rc)))
put("E_mcf", 1 - ll1 / ll0); cs <- 1 - exp(2 * (ll0 - ll1) / nE); put("E_cs", cs); put("E_nag", cs / (1 - exp(2 * ll0 / nE)))
vE <- car::vif(mE); put("E_vif", vE[[1]])
for (v in c("area_k", "ecc100")) { k <- c(area_k = "area", ecc100 = "ecc")[[v]]
  mbt <- glm(as.formula(paste("y ~ area_k + ecc100 + I(", v, "* log(", v, "))")), family = binomial, data = rc)
  put(paste0("E_bt_p_", k), tail(summary(mbt)$coefficients[, 4], 1)) }
pE <- fitted(mE)
hlq <- cut(pE, quantile(pE, 0:10 / 10), include.lowest = TRUE); oE <- tapply(rc$y, hlq, sum); eE <- tapply(pE, hlq, sum); nq <- tapply(rc$y, hlq, length)
HL <- sum((oE - eE)^2 / (eE * (1 - eE / nq))); put("E_hl", HL); put("E_hl_p", pchisq(HL, 8, lower.tail = FALSE))
cdE <- cooks.distance(mE); put("E_cook_max", max(cdE)); put("E_n_cook", sum(cdE > 4 / nE)); put("E_cook_cut", 4 / nE)
rdE <- rstandard(mE); put("E_n_r3", sum(abs(rdE) > 3)); put("E_n_r2", sum(abs(rdE) > 2)); put("E_lev_max", max(hatvalues(mE))); put("E_lev_cut", 3 * 3 / nE)
mE2 <- update(mE, data = rc[cdE <= 4 / nE, ])
put("E_drop_or_area", exp(coef(mE2)[["area_k"]])); put("E_drop_or_ecc", exp(coef(mE2)[["ecc100"]]))
put("E_pmin", min(pE)); put("E_pmax", max(pE))
yhat <- as.integer(pE > 0.5); tp <- sum(yhat == 1 & rc$y == 1); tn <- sum(yhat == 0 & rc$y == 0); fp <- sum(yhat == 1 & rc$y == 0); fn <- sum(yhat == 0 & rc$y == 1)
put("E_tp", tp); put("E_tn", tn); put("E_fp", fp); put("E_fn", fn); put("E_acc", (tp + tn) / nE)
put("E_sens", tp / (tp + fn)); put("E_spec", tn / (tn + fp)); put("E_ppv", tp / (tp + fp))
rkE <- rank(pE); aucE <- (sum(rkE[rc$y == 1]) - sum(rc$y) * (sum(rc$y) + 1) / 2) / (sum(rc$y) * sum(1 - rc$y)); put("E_auc", aucE)
thr <- sort(unique(pE)); J <- sapply(thr, function(c0) mean(pE[rc$y == 1] >= c0) + mean(pE[rc$y == 0] < c0) - 1)
cbest <- thr[which.max(J)]; put("E_youden_cut", cbest); put("E_youden_sens", mean(pE[rc$y == 1] >= cbest)); put("E_youden_spec", mean(pE[rc$y == 0] < cbest))
put("E_brier", mean((pE - rc$y)^2)); put("E_brier0", mean((mean(rc$y) - rc$y)^2))
foldE <- ((seq_len(nE) - 1) %% 10) + 1
cvacc <- function(f) mean(sapply(1:10, function(k) { m <- glm(f, family = binomial, data = rc[foldE != k, ]); mean((predict(m, rc[foldE == k, ], type = "response") > 0.5) == rc$y[foldE == k]) }))
put("E_cv_acc", cvacc(y ~ area_k + ecc100)); put("E_full_cv_acc", cvacc(formula(fullE)))
rkF <- rank(fitted(fullE)); put("E_full_auc", (sum(rkF[rc$y == 1]) - sum(rc$y) * (sum(rc$y) + 1) / 2) / (sum(rc$y) * sum(1 - rc$y)))
dl <- pE * (1 - pE); put("E_ame_area", mean(dl) * cE["area_k", 1]); put("E_ame_ecc", mean(dl) * cE["ecc100", 1])
ndE <- data.frame(area_k = c(11.5, 14.5), ecc100 = c(86, 90)); prE <- predict(mE, ndE, type = "response")
put("E_pr_small", prE[[1]]); put("E_pr_large", prE[[2]])
mP <- glm(y ~ area_k + ecc100, family = binomial("probit"), data = rc)
put("E_probit_ratio_area", cE["area_k", 1] / coef(mP)[["area_k"]]); put("E_probit_aic", AIC(mP))

## ---------------- Prologue: Galton (1886) and the fertilizer teaching table ----------------
G <- D("galton_heights.csv"); mG <- lm(child ~ parent, data = G)
put("S_n", nrow(G)); put("S_b0", coef(mG)[[1]]); put("S_b1", coef(mG)[[2]]); put("S_r", cor(G$parent, G$child)); put("S_r2", summary(mG)$r.squared)
put("S_p_b1", summary(mG)$coefficients[2, 4])
put("S_mp", mean(G$parent)); put("S_mc", mean(G$child)); put("S_sdp", sd(G$parent)); put("S_sdc", sd(G$child))
tall <- G$parent >= 71; short <- G$parent <= 65.5
put("S_tall_n", sum(tall)); put("S_tall_p", mean(G$parent[tall])); put("S_tall_c", mean(G$child[tall]))
put("S_short_n", sum(short)); put("S_short_p", mean(G$parent[short])); put("S_short_c", mean(G$child[short]))
put("S_tall_keep", (mean(G$child[tall]) - mean(G$child)) / (mean(G$parent[tall]) - mean(G$parent)))
put("S_short_keep", (mean(G$child[short]) - mean(G$child)) / (mean(G$parent[short]) - mean(G$parent)))
put("S_pred725", predict(mG, data.frame(parent = 72.5))[[1]]); put("S_pred64", predict(mG, data.frame(parent = 64))[[1]])
mGr <- lm(parent ~ child, data = G); put("S_rev_b1", coef(mGr)[[2]])
put("S_mp_cm", mean(G$parent) * 2.54); put("S_mc_cm", mean(G$child) * 2.54)
put("S_tall_dp", mean(G$parent[tall]) - mean(G$parent)); put("S_tall_dc", mean(G$child[tall]) - mean(G$child))
put("S_short_dp", mean(G$parent) - mean(G$parent[short])); put("S_short_dc", mean(G$child) - mean(G$child[short]))
clsm <- tapply(G$child, G$parent, mean); put("S_cls64", clsm[["64"]]); put("S_cls73", clsm[["73"]]); put("S_cls_range", clsm[["73"]] - clsm[["64"]])
ctall <- G$child >= 72; put("S_ctall_n", sum(ctall)); put("S_ctall_c", mean(G$child[ctall])); put("S_ctall_p", mean(G$parent[ctall]))
fy <- data.frame(fert = c(20, 40, 60, 80, 100), yield = c(18, 25, 32, 39, 45)); mF <- lm(yield ~ fert, data = fy)
put("S_f_b0", coef(mF)[[1]]); put("S_f_b1", coef(mF)[[2]]); put("S_f_b1_10", 10 * coef(mF)[[2]]); put("S_f_r2", summary(mF)$r.squared)
put("S_f_sse", sum(resid(mF)^2)); put("S_f_resmax", max(abs(resid(mF)))); put("S_f_pred70", predict(mF, data.frame(fert = 70))[[1]])
put("S_f_p_b1", summary(mF)$coefficients[2, 4])
mF0 <- lm(yield ~ 0 + fert, data = fy); put("S_f0_b1", coef(mF0)[[1]]); put("S_f0_r2", summary(mF0)$r.squared); put("S_f0_sse", sum(resid(mF0)^2))
put("S_f0_pred20", predict(mF0, data.frame(fert = 20))[[1]])

dir.create(file.path(root, "results"), showWarnings = FALSE)
write(toJSON(F, auto_unbox = TRUE, digits = NA, pretty = TRUE), file.path(root, "results", "facts_R.json"))
cat("facts_R.json:", length(F), "keys\n")
