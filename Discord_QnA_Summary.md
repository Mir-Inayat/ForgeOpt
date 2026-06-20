# OGC 2026 Discord Q&A Summary

This document summarizes the important discussions, clarifications, and rules mentioned in the OGC 2026 Discord server channels.

## 1. Algorithm & Execution Details

*   **Block Order & Stacking:** 
    *   The sequence in which blocks enter or exit within the same bay and day is determined strictly by the order provided in the output list.
    *   Blocks **cannot** be stacked over one another. Block layer levels are constants and cannot be altered.
*   **Time Limits:** 
    *   Time limits for hidden test instances will range from tens of seconds to tens of minutes. 
    *   Execution time doesn't depend purely on block count (a 100-block instance may timeout sooner than a 300-block instance depending on constraint density). 
    *   *Tip:* Use the baseline code execution time as a benchmark and test algorithms under various time constraints (e.g., 30s, 2m, 5m). Timeout reports are sent via email after submission.
*   **Other Programming Languages:** You can develop your algorithm in languages like C++, Rust, or Java. They must be compiled as a library or called via subprocess from `myalgorithm.py` and run on the evaluation server without dependency errors.
*   **Solver Constraints:**
    *   **Commercial:** Gurobi and FICO Xpress are supported. It is unlikely that other commercial solvers will be added to the evaluation server.
    *   **Open-Source:** Other open-source solvers can be requested and may be allowed after internal testing by the organizers.
    *   **Gurobi Version:** If using Gurobi via non-Python executables, link exactly to the shared library `libgurobi130.so` (version 13.0.2).

## 2. Evaluation & Leaderboard

*   **Leaderboard Mechanics:** The leaderboard always reflects your **latest** submission, *not* your best submission. Make sure your final submission is your strongest solution.
*   **Evaluation Feedback:** The evaluation server will send an email report containing objective values (if feasible) or a timeout status for each hidden problem instance.
*   **Hidden Problem Instances:** Hidden instances will share similar characteristics and complexity with the public instances released at the same time. The number of hidden instances becomes apparent after your first successful submission (based on the email report).
*   **Bugs Addressed:** 
    *   A bug in the solution checker (Stages 2/3 and Stage 5) incorrectly rejecting valid ENTRY/EXIT orders was fixed in `util.py`.
    *   The `Z2` objective discrepancy (missing floor function in code compared to problem statement) was fixed.

## 3. Team & Participation Rules

*   **Team Formation:** Members can only be added or removed during the registration period (extended to June 12, 2026). Once registration closes, team composition is locked and must remain identical from the preliminaries to the finals.
*   **Submission Limits:** There is a 12-hour cooldown between submissions. You can submit at any time during the competition period (no daily tasks).
*   **Final Presentation:** For finalist teams, **at least one member** must attend the presentation in Korea in person. Presentations are encouraged to be in English. Travel expenses are not provided by the organizers.
*   **Paper Publication:** Participants are welcome to write and publish research papers based on their algorithms after the competition. OGC instances and problem statements will be archived on GitHub for citation.

## 4. Licenses (Gurobi & Xpress)

*   **Gurobi:** Eligible users should use the standard self-service Academic License process. Non-academic participants can request a license via the Gurobi Contact Us form, mentioning OGC 2026.
*   **FICO Xpress:** Request a license by emailing `support@optimasolution.co.kr` and stating participation in OGC 2026.

## 5. Miscellaneous Links & Tips

*   **Past Archives:** Past challenge archives are available [here](https://ogchallenge.github.io/ogc/).
*   **Community Benchmark:** In the #general chat, a participant mentioned that the best possible solution for `prob_1` is around 1022.7.
