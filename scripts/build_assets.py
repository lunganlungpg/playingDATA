"""Regenerate every static PNG figure and deterministic GIF under docs/assets/."""

from __future__ import annotations

import sys
from pathlib import Path

import statsmodels.api as sm

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.animate import (  # noqa: E402
    animate_dance_of_the_p_values,
    animate_disappearing_act,
    animate_fishing_expedition,
    animate_p_value_rain,
    animate_slot_machine,
    save_gif,
)
from src.figures import (  # noqa: E402
    plot_bh_staircase,
    plot_buffet_lollipop,
    plot_correlation_heatmap,
    plot_deletion_dose_response,
    plot_false_positive_risk_icon_array,
    plot_family_error_curve,
    plot_forest_summary,
    plot_forking_paths_tree,
    plot_ghost_points,
    plot_hark_p_histogram,
    plot_null_p_histogram,
    plot_power_curve,
    plot_specification_curve,
    plot_the_cliff,
    plot_twin_labs_mini_forest,
    plot_type_m_exaggeration,
    plot_winners_curse,
    plot_wrong_vs_right_permutation,
)
from src.redemption import (  # noqa: E402
    deletion_dose_response,
    difference_between_studies,
    effect_size_report,
    family_error_curve,
    fixed_effect_meta,
    holdout_check,
    max_stat_permutation_test,
    multiple_testing_table,
    run_multiverse,
    wrong_permutation_test,
)
from src.sins import buffet, delete_until_significant, hark  # noqa: E402
from src.style import save_figure  # noqa: E402
from src.torture_chamber import (  # noqa: E402
    SPLIT_SEED,
    get_confession_seed,
    make_jazz_and_exams,
    make_lifestyle_survey,
    make_miracle_gummies_trial,
    make_twin_labs,
)


def main() -> int:
    """Build all static figures and animated GIFs deterministically."""
    gifs_dir = REPO_ROOT / "docs" / "assets" / "gifs"
    gifs_dir.mkdir(parents=True, exist_ok=True)

    # Module 00
    s0 = get_confession_seed("00_single_study")
    save_figure(plot_null_p_histogram(n_studies=10_000, seed=s0), "00_null_p_histogram")
    save_figure(
        plot_false_positive_risk_icon_array(prior_true=0.10, power=0.50),
        "00_false_positive_risk_icon_array",
    )
    save_gif(animate_p_value_rain(n_studies=200, seed=s0), gifs_dir / "00_p_value_rain.gif", fps=4)

    # Module 01
    s1 = get_confession_seed("01_buffet")
    df1 = make_miracle_gummies_trial(n_per_group=40, n_outcomes=20, seed=s1)
    res1 = buffet(df1)
    mt1 = multiple_testing_table(res1.p_values)
    curve1 = family_error_curve(k_max=100, n_labs=2000, seed=s1)
    save_figure(plot_buffet_lollipop(res1), "01_buffet_lollipop")
    save_figure(plot_family_error_curve(curve1), "01_family_error_curve")
    save_figure(plot_bh_staircase(mt1), "01_bh_staircase")
    save_gif(animate_slot_machine(res1), gifs_dir / "01_slot_machine.gif", fps=4)

    # Module 02
    s2 = get_confession_seed("02_hark")
    df2 = make_lifestyle_survey(n=200, n_vars=30, seed=s2)
    res2 = hark(df2)
    wrong2 = wrong_permutation_test(df2[res2.var_a], df2[res2.var_b], n_perm=2000, seed=s2)
    right2 = max_stat_permutation_test(df2, n_perm=2000, seed=s2)
    hold2 = holdout_check(df2, split_seed=SPLIT_SEED, frac=0.5)
    save_figure(plot_correlation_heatmap(res2), "02_correlation_heatmap")
    save_figure(plot_hark_p_histogram(res2), "02_hark_p_histogram")
    save_figure(plot_wrong_vs_right_permutation(wrong2, right2), "02_wrong_vs_right_permutation")
    save_figure(plot_winners_curse(hold2), "02_winners_curse")
    save_gif(
        animate_fishing_expedition(df2, res2), gifs_dir / "02_fishing_expedition.gif", fps=4
    )

    # Module 03
    s3 = get_confession_seed("03_jazz")
    df3 = make_jazz_and_exams(n=40, seed=s3)
    x3 = df3["jazz_hours_per_week"].to_numpy()
    y3 = df3["exam_score"].to_numpy()
    path3 = delete_until_significant(
        x3, y3, direction=+1, max_deletions=6, seed=s3, participant_ids=df3["participant_id"]
    )
    dose3 = deletion_dose_response(n=40, max_k=12, n_seeds=1000, seed=100_000)
    mv3 = run_multiverse(x3, y3)
    hack_fit = sm.OLS(y3[path3.kept_mask], sm.add_constant(x3[path3.kept_mask])).fit()
    hack_bounds = hack_fit.conf_int(alpha=0.05)[1]
    hack_ci = (float(hack_bounds[0]), float(hack_bounds[1]))
    save_figure(plot_ghost_points(df3, path3), "03_ghost_points")
    save_figure(plot_deletion_dose_response(dose3), "03_deletion_dose_response")
    save_figure(
        plot_specification_curve(mv3, path3.final_slope, hack_ci, path3.final_p),
        "03_specification_curve",
    )
    save_figure(plot_forking_paths_tree(path3), "03_forking_paths_tree")
    save_gif(animate_disappearing_act(df3, path3), gifs_dir / "03_disappearing_act.gif", fps=4)

    # Module 04
    sa = get_confession_seed("04_lab_a")
    sb = get_confession_seed("04_lab_b")
    df4 = make_twin_labs(true_d=0.4, n_per_group=50, seed_a=sa, seed_b=sb)
    lab_a = df4[df4["lab"] == "Lab A"]
    lab_b = df4[df4["lab"] == "Lab B"]
    rep_a = effect_size_report(
        lab_a.loc[lab_a["group"] == "treatment", "outcome"],
        lab_a.loc[lab_a["group"] == "control", "outcome"],
    )
    rep_b = effect_size_report(
        lab_b.loc[lab_b["group"] == "treatment", "outcome"],
        lab_b.loc[lab_b["group"] == "control", "outcome"],
    )
    diff4 = difference_between_studies(rep_a.hedges_g, rep_a.se_g, rep_b.hedges_g, rep_b.se_g)
    meta4 = fixed_effect_meta([rep_a.hedges_g, rep_b.hedges_g], [rep_a.se_g, rep_b.se_g])
    save_figure(plot_the_cliff(rep_a.p_value, rep_b.p_value), "04_the_cliff")
    save_figure(plot_twin_labs_mini_forest(rep_a, rep_b), "04_twin_labs_mini_forest")
    save_figure(plot_forest_summary(rep_a, rep_b, diff4, meta4), "04_forest_plot")
    save_figure(plot_power_curve(true_d=0.4, n_obs=50), "04_power_curve")
    save_figure(
        plot_type_m_exaggeration(true_d=0.4, n_per_group=50, seed=sa),
        "04_type_m_exaggeration",
    )
    save_gif(
        animate_dance_of_the_p_values(d=0.4, n_per_group=50, seed=sa),
        gifs_dir / "04_dance_of_the_p_values.gif",
        fps=5,
    )

    print("Built all 18 static PNGs and 5 GIFs cleanly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
