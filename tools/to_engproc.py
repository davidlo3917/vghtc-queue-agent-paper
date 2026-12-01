"""Build engproc/main.tex and engproc/main_zhtw.tex (MDPI Engineering Proceedings class) from the IEEE-format sources.
Body text is carried over unchanged; only the wrapper, floats, cross-reference words and the reference list change format."""
import re, sys
SRC, OUT = sys.argv[1], sys.argv[2]

def cut(s, a, b):
    i, j = s.index(a), s.index(b)
    return s[i:j]

def rep(s, old, new, n=1):
    assert s.count(old) == n, (s.count(old), old[:60])
    return s.replace(old, new)

def tables(body, lang):
    def one(m):
        t = m.group(0)
        wide = "tab:related" in t
        t = re.sub(r"\\begin\{table\*?\}\[t\]", r"\\begin{table}[H]", t).replace("\\end{table*}", "\\end{table}")
        t = re.sub(r"\\(centering|footnotesize)\n", "", t)
        t = re.sub(r"\\setlength\{\\tabcolsep\}\{[^}]*\}\n", "", t)
        spec = re.search(r"\\begin\{tabular\}\{(.*)\}\n", t).group(1)
        if wide:
            new = "\\begin{adjustwidth}{-\\extralength}{0cm}\n\\renewcommand{\\arraystretch}{1.45}\n\\begin{tabularx}{\\fulllength}{P{2.9cm}P{2.2cm}P{2.8cm}P{3.7cm}L}\n"
            t = t.replace("\\end{tabular}", "\\end{tabularx}\n\\end{adjustwidth}")
        else:
            new = "\\begin{tabularx}{\\textwidth}{" + spec.replace("c", "C") + "}\n"
            t = t.replace("\\end{tabular}", "\\end{tabularx}")
        t = t.replace("\\begin{tabular}{" + spec + "}\n", new)
        if lang == "zh":  # MDPI captions end with a period (the English ones get theirs below)
            t, n = re.subn(r"(\\caption\{.*[^。])\}\n", r"\1。}\n", t)
            assert n == 1, n
        assert t.count("\\hline") == 3, t.count("\\hline")
        for rule in ("\\toprule", "\\midrule", "\\bottomrule"):
            t = t.replace("\\hline", rule, 1)
        return t
    return re.sub(r"\\begin\{table\*?\}.*?\\end\{table\*?\}", one, body, flags=re.S)

def common(body):
    body = body.replace("\\begin{figure}[t]", "\\begin{figure}[H]").replace("\\begin{algorithm}[t]", "\\begin{algorithm}[!htbp]")
    body = body.replace("width=\\columnwidth", "width=0.62\\textwidth").replace("bar width=5pt", "bar width=11pt")
    for a, b in (("height=2.8cm", "height=3.7cm"), ("height=3.2cm", "height=3.7cm"), ("height=3.4cm", "height=4.5cm"), ("height=4.0cm", "height=4.5cm")):
        body = body.replace(a, b)
    return body

REFS = {
 "nhi2025": "National Health Insurance Administration. Average Outpatient Visits per Person and Top 20 Diseases, 2025 (in Chinese). Available online: \\url{https://www.nhi.gov.tw/ch/cp-6015-0907b-3023-1.html} (accessed on \\todo{day month year}).",
 "moi2026": "Department of Household Registration, Ministry of the Interior. Population Statistics, End of October 2026 (in Chinese), as reported by the Central News Agency on 10 November 2026. Available online: \\url{https://www.cna.com.tw/news/aipl/202611100077.aspx} (accessed on \\todo{day month year}).",
 "ang2016": "Ang, E.; Kwasnick, S.; Bayati, M.; Plambeck, E.L.; Aratow, M. Accurate emergency department wait time prediction. \\textit{Manuf. Serv. Oper. Manag.} \\textbf{2016}, \\textit{18}, 141--156.",
 "senderovich2015": "Senderovich, A.; Weidlich, M.; Gal, A.; Mandelbaum, A. Queue mining for delay prediction in multi-class service processes. \\textit{Inf. Syst.} \\textbf{2015}, \\textit{53}, 278--295. \\url{https://doi.org/10.1016/j.is.2015.03.010}.",
 "shin2024": "Shin, J.; Lee, D.A.; Kim, J.; Lim, C.; Choi, B.-K. Dissatisfaction-considered waiting time prediction for outpatients with interpretable machine learning. \\textit{Health Care Manag. Sci.} \\textbf{2024}, \\textit{27}, 370--390. \\url{https://doi.org/10.1007/s10729-024-09676-5}.",
 "guo2025": "Guo, L.L.; et al. Predicting waiting times for medical tasks in a pediatric hospital using machine learning: Comprehensive, retrospective, real-world study. \\textit{JMIR Med. Inform.} \\textbf{2025}, \\textit{13}, e77297. \\url{https://doi.org/10.2196/77297}.",
 "pak2021": "Pak, A.; Gannon, B.; Staib, A. Predicting waiting time to treatment for emergency department patients. \\textit{Int. J. Med. Inform.} \\textbf{2021}, \\textit{145}, 104303.",
 "chocron2024": "Chocron, E.; Cohen, I.; Feigin, P. Delay prediction for managing multiclass service systems: An investigation of queueing theory and machine learning approaches. \\textit{IEEE Trans. Eng. Manag.} \\textbf{2024}, \\textit{71}, 4469--4479.",
 "zhang2023": "Zhang, H.; et al. How to adjust the expected waiting time to improve patient's satisfaction? \\textit{BMC Health Serv. Res.} \\textbf{2023}, \\textit{23}, 455. \\url{https://doi.org/10.1186/s12913-023-09385-9}.",
 "koenker1978": "Koenker, R.; Bassett, G. Regression quantiles. \\textit{Econometrica} \\textbf{1978}, \\textit{46}, 33--50.",
 "arrow1951": "Arrow, K.J.; Harris, T.; Marschak, J. Optimal inventory policy. \\textit{Econometrica} \\textbf{1951}, \\textit{19}, 250--272.",
 "pedregosa2011": "Pedregosa, F.; et al. Scikit-learn: Machine learning in Python. \\textit{J. Mach. Learn. Res.} \\textbf{2011}, \\textit{12}, 2825--2830.",
}

HEAD = r"""%% %(name)s: %(langnote)s in the MDPI Engineering Proceedings format (Engineering_proceedings_Template.docx).
%% Generated from ../%(name)s (IEEE format); the body text is the same. Compile with %(engine)s.
%% The Definitions/ folder is MDPI's official LaTeX class and must stay next to this file.
%% Red [TODO: ...] items in the PDF need the authors' input before submission.
\documentclass[engproc,proceedingpaper,submit,moreauthors]{Definitions/mdpi}
\firstpage{1}
\makeatletter
\setcounter{page}{\@firstpage}
\makeatother
\pubvolume{1}
\issuenum{1}
\articlenumber{0}
\pubyear{2026}
\copyrightyear{2026}
\datereceived{ }
\daterevised{ }
\dateaccepted{ }
\datepublished{ }

\usepackage{algorithm}
\usepackage{algorithmic}
\usetikzlibrary{positioning,arrows.meta%(tikzextra)s}
\usepackage{pgfplots}
\pgfplotsset{compat=1.17, /pgf/number format/assume math mode=true}
\newcolumntype{P}[1]{>{\raggedright\arraybackslash}m{#1}}
\newcommand{\todo}[1]{\textcolor{red}{[TODO: #1]}}
%(langsetup)s
%(names)s
"""

EN_FRONT = r"""
\Title{Quantile-Based Departure Time Recommendation for Outpatients Using Publicly Available Hospital Queue Display Data \textsuperscript{\dag}}

\Author{Chih-Wei Lo *, Po-Jen Cheng and Chia-Chu Chang}
\AuthorNames{Chih-Wei Lo, Po-Jen Cheng and Chia-Chu Chang}

\address[1]{Degree Program of Artificial Intelligence, National Chung Hsing University, Taichung 402, Taiwan; iloveu.summer@smail.nchu.edu.tw (P.-J.C.); dorachang0402@gmail.com (C.-C.C.)}
\corres{Correspondence: davidlo@smail.nchu.edu.tw}
\firstnote{Presented at the 7th International Conference on Electronic Communications, Internet of Things and Big Data 2027 (ICEIB 2027), New Taipei, Taiwan, 23--25 April 2027.}

%% The template asks for a single paragraph of about 100 words; the full six-sentence abstract is in ../main.tex.
\abstract{Outpatient visits are routine in Taiwan, yet hospital queue displays give no indication of when a patient should leave home. However, point prediction of the call time from public display data saturates: on five weeks of minute-level records from \hospital{}, only 48\% of a tuned gradient-boosting model's predictions fall within $\pm$10~min. To address this, we propose \sysname{}, which notifies the patient once a low quantile of the remaining time, estimated by gradient-boosted quantile regression, no longer exceeds the travel time. On eight unseen weekdays with all parameters fixed in advance, patients who need not leave before calling begins missed their turn in 3.5--5.1\% of cases at a 5\% target, and their mean wait after arrival fell from 109--164~min to 29--72~min.}

\keyword{outpatient waiting time; queue display; quantile regression; gradient boosting; decision support}

\begin{document}

"""

ZH_FRONT = r"""
\Title{基於醫院公開看診燈號資料與分位數回歸之門診病人出門時間建議 \textsuperscript{\dag}}

\Author{羅志緯 *、鄭博仁、張佳筑}
\AuthorNames{羅志緯、鄭博仁、張佳筑}

\address[1]{國立中興大學人工智慧學位學程，臺中 402，臺灣；iloveu.summer@smail.nchu.edu.tw（鄭博仁）；dorachang0402@gmail.com（張佳筑）}
\corres{Correspondence: davidlo@smail.nchu.edu.tw}
\firstnote{發表於 7th International Conference on Electronic Communications, Internet of Things and Big Data 2027 (ICEIB 2027)，臺灣新北，2027 年 4 月 23--25 日。}

%% 範本要求摘要為一段、約 100 個英文字；完整的六句摘要見 ../main_zhtw.tex。
\abstract{在臺灣，看門診是日常，但病人從醫院的看診燈號看不出自己幾點該出門。然而，只用公開燈號資料預測叫號時間，準確度有其上限：以\hospital{}五週、每分鐘一筆的紀錄來看，調校過的梯度提升模型只有 48\% 的預測落在 $\pm$10 分鐘內。為此，我們提出病人端的代理程式 \sysname{}：以梯度提升分位數回歸估計「最快還要多久輪到」，這個時間一旦不超過交通時間就通知病人出門。在事先固定所有參數、開發過程從未使用的 8 個平日，對於不必在開始叫號前就出門的病人，以 5\% 為目標時過號率為 3.5--5.1\%，到場後的平均等待由 109--164 分鐘降為 29--72 分鐘。}

\keyword{門診候診時間；看診燈號；分位數回歸；梯度提升；決策支援}

\begin{document}

"""

BACK = r"""
\vspace{6pt}

%% Back matter required by the template. Every item below is the authors' own declaration: replace each TODO.
\authorcontributions{\todo{CRediT statement, e.g., ``Conceptualization, X.X. and Y.Y.; methodology, X.X.; software, X.X.; validation, X.X.; formal analysis, X.X.; data curation, X.X.; writing---original draft preparation, X.X.; writing---review and editing, X.X.; supervision, X.X. All authors have read and agreed to the published version of the manuscript.''}}

\funding{\todo{``This research received no external funding'' or ``This research was funded by NAME OF FUNDER, grant number XXX''.}}

\institutionalreview{\todo{Suggested, for the authors to confirm: ``Not applicable.'' The study used only publicly displayed queue numbers, which contain no patient identifiers, and simulated patients.}}

\informedconsent{\todo{Suggested, for the authors to confirm: ``Not applicable.''}}

\dataavailability{\todo{State where the collected display records and the analysis code can be obtained, or why they are not shared.}}

\acknowledgments{\todo{The template requires disclosing any use of generative AI: ``During the preparation of this manuscript, the authors used [tool name, version information] for the purposes of [description of use]. The authors have reviewed and edited the output and take full responsibility for the content of this publication.'' Add other acknowledgments here, or delete this section if none apply.}}

\conflictsofinterest{\todo{Suggested, for the authors to confirm: ``The authors declare no conflicts of interest.''}}

\abbreviations{Abbreviations}{
The following abbreviations are used in this manuscript:\\

\noindent
\begin{tabular}{@{}ll}
AUC & Area under the receiver operating characteristic curve\\
GRU & Gated recurrent unit\\
HIS & Hospital information system\\
MAE & Mean absolute error\\
MedAE & Median absolute error
\end{tabular}
}

\begin{adjustwidth}{-\extralength}{0cm}
\reftitle{%(reftitle)s}
\begin{thebibliography}{999}
%(bib)s
\end{thebibliography}

\PublishersNote{}
\end{adjustwidth}
\end{document}
"""

for name in ("main.tex", "main_zhtw.tex"):
    zh = name == "main_zhtw.tex"
    s = open(f"{SRC}/{name}", encoding="utf-8").read()
    first = "\\section{緒論}" if zh else "\\section{Introduction}"
    body = cut(s, first, "\\begin{thebibliography}{00}")
    keys = re.findall(r"\\bibitem\{([^}]*)\}", s)
    body = common(tables(body, "zh" if zh else "en"))
    if zh:
        body = body.replace("\\eqref{", "式~\\eqref{")
        names = "\\newcommand{\\hospital}{臺中榮民總醫院}\n\\newcommand{\\sysname}{Queue Agent}"
        langsetup = r"""\usepackage{xeCJK}
% Latin text: TeX Gyre Pagella, the Palatino clone that matches the MDPI class; Chinese: Noto Serif CJK TC.
\setmainfont{TeX Gyre Pagella}
\setCJKmainfont{Noto Serif CJK TC}[ItalicFont=Noto Serif CJK TC, BoldFont=Noto Serif CJK TC Bold, BoldItalicFont=Noto Serif CJK TC Bold, SlantedFont=Noto Serif CJK TC, SmallCapsFont=Noto Serif CJK TC]
\setCJKsansfont{Noto Sans CJK TC}
\setCJKmonofont{Noto Sans CJK TC}
\floatname{algorithm}{演算法}
\renewcommand{\algorithmicrequire}{\textbf{輸入：}}
\AtBeginDocument{\renewcommand{\figurename}{圖}\renewcommand{\tablename}{表}}"""
        head = HEAD % dict(name=name, langnote="Traditional Chinese version", engine="XeLaTeX", tikzextra=",shapes.geometric", langsetup=langsetup, names=names)
        # XeLaTeX: microtype's protrusion fails on the class's legacy symbol fonts, so switch it off
        head = head.replace("\\documentclass[", "\\PassOptionsToPackage{protrusion=false,expansion=false}{microtype}\n\\documentclass[")
        front, reftitle = ZH_FRONT, "參考文獻"
    else:
        body = body.replace("Fig.~\\ref", "Figure~\\ref")
        body = rep(body, "Differentiating \\eqref{eq:cost}", "Differentiating Equation~\\eqref{eq:cost}")
        body = rep(body, "the baseline estimate \\eqref{eq:baseline}", "the baseline estimate of Equation~\\eqref{eq:baseline}")
        body = rep(body, "and the baseline \\eqref{eq:baseline})", "and the baseline of Equation~\\eqref{eq:baseline})")
        body = rep(body, "Baseline \\eqref{eq:baseline} &", "Baseline, Equation~\\eqref{eq:baseline} &")
        # theorem-like blocks use the class's own environments
        body = rep(body, "\\textit{Proposition 1.} If $X_t$", "\\begin{Proposition}\nIf $X_t$")
        body = rep(body, "$a^\\ast = F_t^{-1}\\big(c_e/(c_e+c_l)\\big)$.\n", "$a^\\ast = F_t^{-1}\\big(c_e/(c_e+c_l)\\big)$.\n\\end{Proposition}\n")
        body = rep(body, "\\textit{Proof.} Differentiating", "\\begin{proof}\nDifferentiating")
        body = rep(body, " \\hfill$\\blacksquare$\n", "\n\\end{proof}\n")
        body = rep(body, "\\section{Conclusion}\\label{sec:conclusion}", "\\section{Conclusions}\\label{sec:conclusion}")
        # MDPI captions: sentence case, closing period
        body = rep(body, "\\caption{Comparison of Approaches from the Viewpoint of a Patient at Home}", "\\caption{Comparison of approaches from the viewpoint of a patient at home.}")
        body = rep(body, "\\caption{Point Prediction on the Test Week (minutes)}", "\\caption{Point prediction on the test week (minutes).}")
        body = rep(body, "\\caption{Miss Rate (\\%) / Median Idle Wait (min) on Eight Unseen Weekdays}", "\\caption{Miss rate (\\%)/median idle wait (min) on eight unseen weekdays.}")
        MON = {"Oct": "October", "Nov": "November"}
        body = re.sub(r"(Oct|Nov)\.~(\d+)--(Oct|Nov)\.~(\d+)", lambda m: f"{m[2]}~{MON[m[1]]}--{m[4]}~{MON[m[3]]}", body)
        body = re.sub(r"(Oct|Nov)\.~(\d+) to (Oct|Nov)\.~(\d+), (\d{4})", lambda m: f"{m[2]}~{MON[m[1]]} to {m[4]}~{MON[m[3]]} {m[5]}", body)
        body = re.sub(r"(Oct|Nov)\.~(\d+)--(\d+)", lambda m: f"{m[2]}--{m[3]}~{MON[m[1]]}", body)
        body = re.sub(r"(Oct|Nov)\.~(\d+)", lambda m: f"{m[2]}~{MON[m[1]]}", body)
        assert not re.search(r"(Oct|Nov)\.", body)
        names = "\\newcommand{\\hospital}{Taichung Veterans General Hospital}\n\\newcommand{\\sysname}{Queue Agent}"
        head = HEAD % dict(name=name, langnote="English version", engine="pdfLaTeX", tikzextra="", langsetup="", names=names)
        front, reftitle = EN_FRONT, "References"
    bib = "\n".join((("% TODO verify: the 20.79% figure was read from the CNA report; check it against the Department's own table.\n" if k == "moi2026" else "")
                     + f"\\bibitem{{{k}}} {REFS[k]}") for k in keys)
    out = head + front + body.rstrip() + "\n" + BACK % dict(reftitle=reftitle, bib=bib)
    open(f"{OUT}/{name}", "w", encoding="utf-8").write(out)
    left = [p for p in ("\\hline", "table*", "[t]", "\\columnwidth", "Fig.~", "IEEE", "\\footnotesize") if p in out]
    print(name, "written;", len(keys), "refs; leftovers:", left)
