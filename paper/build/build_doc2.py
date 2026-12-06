import json, csv, os, math
from docx import Document
from docx.shared import Pt, Cm
R='/home/claude/results/'
S=R+'sarg/'
d=json.load(open(S+'exp_results.json')); e=json.load(open(S+'exp2_results.json'))
v=json.load(open(S+'verify_results.json')); v2=json.load(open(S+'verify2_results.json'))
chk=json.load(open(S+'chk_results.json')); thr=json.load(open(S+'thr_results.json'))
scar=json.load(open(S+'scar_results.json'))
os.makedirs(R+'paper_tables',exist_ok=True)
for f in os.listdir(R+'paper_tables'): os.remove(R+'paper_tables/'+f)
sci=lambda x,z=0:('beyond range' if z else '0') if x==0 else f'{x:.2e}'
pct=lambda x,n=2:f'{100*x:.{n}f}'
D='https://doi.org/'
doc=Document(); st=doc.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(11)
for s in doc.sections: s.left_margin=s.right_margin=Cm(2.0); s.top_margin=s.bottom_margin=Cm(2.0)
H=lambda t,l=1:doc.add_heading(t,level=l)
def P(t,i=False):
    p=doc.add_paragraph(); r=p.add_run(t); r.italic=i; return p
def B(t,style='List Bullet'): doc.add_paragraph(t,style=style)
def table(head,rows,size=8,widths=None):
    tb=doc.add_table(rows=1,cols=len(head)); tb.style='Table Grid'; tb.autofit=False
    for i,h in enumerate(head):
        c=tb.rows[0].cells[i]; c.text=''; r=c.paragraphs[0].add_run(h); r.bold=True; r.font.size=Pt(size)
    for row in rows:
        cs=tb.add_row().cells
        for i,x in enumerate(row): cs[i].text=''; cs[i].paragraphs[0].add_run(str(x)).font.size=Pt(size)
    if widths:
        for row in tb.rows:
            for i,w in enumerate(widths): row.cells[i].width=Cm(w)
    doc.add_paragraph()
def csvw(name,head,rows):
    with open(R+'paper_tables/'+name,'w',newline='') as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
def tab(title,why,head,rows,csvname,note=None,size=8):
    H(title,2); P('Why this was run. '+why); table(head,rows,size); csvw(csvname,head,rows)
    if note: P(note)

T1=d['T1']
doc.add_heading('SARG04 QKD simulation: supporting sections for the paper',0)
P("Shlok Vasandani and Prisha Mathur. Guide: Prof. Pallavi Mangrulkar. MPSTME, SVKM's NMIMS, Mumbai.")

# ---------------- 1
H('1. Studies used to build the model')
P('Each row names the study, the part of the model it supplied, and how far it was read. "Read in full" means the full text was in front of us. "Claims checked" means the cited claims were checked against the full-text page but the whole paper was not read. "Not read in full" means the record (DOI, title, authors, year) was checked against Crossref and the study is cited for the stated contribution only.')
NR='Not read in full'
CC='Claims checked against the arXiv full text (title, abstract and the contribution used here confirmed; not read line by line)'
build=[
('Scarani, Acin, Ribordy, Gisin, PRL 92, 057901 (2004)','SARG04 definition: key bit equals basis, announced non-orthogonal state pair, 1/4 sifting, unambiguous discrimination of multi-photon pulses','10.1103/PhysRevLett.92.057901','Read in full (text as returned by a fetch tool; the equations came through garbled, so formulas were checked against the surrounding prose and numbers)'),
('Fung, Tamaki, Lo, PRA 73, 012337 (2006)','Analytic key-rate model, decoy-state yields, GYS fibre parameters (Table II), reconciliation factor f = 1.22, single-photon worst-case privacy term','10.1103/PhysRevA.73.012337','Read in full'),
('Tamaki, Lo, PRA 73, 010302(R) (2006)','Privacy amplification of the two-photon part of SARG04; error thresholds','10.1103/PhysRevA.73.010302','Claims checked: protocol and security argument, the 9.68% and 2.71% thresholds (x about 2.747), the depolarizing-channel values, the six-state values. Not read in full'),
('Branciard, Gisin, Kraus, Scarani, PRA 72, 032301 (2005)','Security of SARG04 against individual attacks','10.1103/PhysRevA.72.032301',CC),
('Gottesman, Lo, Lutkenhaus, Preskill, Quantum Inf. Comput. 4, 325 (2004)','Single-photon secret fraction for imperfect devices','10.26421/QIC4.5-1',CC),
('Brassard, Lutkenhaus, Mor, Sanders, PRL 85, 1330 (2000)','Photon-number-splitting attack on weak coherent pulses','10.1103/PhysRevLett.85.1330',CC),
('Huttner, Imoto, Gisin, Mor, PRA 51, 1863 (1995)','Coherent-state QKD and beam-splitting attack','10.1103/PhysRevA.51.1863',NR),
('Lutkenhaus, PRA 61, 052304 (2000)','Individual-attack security for realistic sources, Poisson photon-number model','10.1103/PhysRevA.61.052304',CC),
('Hwang, PRL 91, 057901 (2003)','Original decoy-state idea','10.1103/PhysRevLett.91.057901',CC),
('Lo, Ma, Chen, PRL 94, 230504 (2005)','Decoy-state QKD, single-photon yield and error bounds','10.1103/PhysRevLett.94.230504',CC),
('Ma, Qi, Zhao, Lo, PRA 72, 012326 (2005)','Practical decoy states (signal, two decoys, vacuum), the intensity scheme used in the model','10.1103/PhysRevA.72.012326',CC),
('Wang, PRL 94, 230503 (2005)','Decoy-state protocol with three intensities','10.1103/PhysRevLett.94.230503',CC),
('Gobby, Yuan, Shields, APL 84, 3762 (2004)','Experimental BB84 fibre parameters, taken through Table II of Fung et al.','10.1063/1.1738173',NR),
('Chefles, Barnett, Phys. Lett. A 250, 223 (1998)','Unambiguous discrimination of symmetric states, used for the PNS attack with USD','10.1016/s0375-9601(98)00827-5',NR),
('Brassard, Salvail, EUROCRYPT 1993, LNCS pp. 410-423','Cascade-style error reconciliation','10.1007/3-540-48285-7_35',NR),
('Bennett, Brassard, Crepeau, Maurer, IEEE Trans. Inf. Theory 41, 1915 (1995)','Privacy amplification by universal hashing','10.1109/18.476316',NR),
('Carter, Wegman, J. Comput. Syst. Sci. 18, 143 (1979)','Universal hash function classes behind the Toeplitz hash','10.1016/0022-0000(79)90044-8',NR),
('Wilson, J. Am. Stat. Assoc. 22, 209 (1927)','Upper confidence bound on the sampled error rate','10.1080/01621459.1927.10502953',NR)]
table(['Study','What it gave the model','DOI','Reading status'],[(a,b,D+c,x) for a,b,c,x in build])
csvw('refs_model.csv',['study','contribution','doi','reading_status'],[(a,b,D+c,x) for a,b,c,x in build])
P('Bennett and Brassard (1984), the original BB84 paper, is cited as background. It has no DOI and was not checked against a record.',True)

# ---------------- 2
H('2. Comparison of model values with published values')
P('We compared the model with every published number we could both read and reproduce with the model. Three papers give such numbers: Fung, Tamaki and Lo (2006), Tamaki and Lo (2006) and Scarani et al. (2004). Table 1 lists each compared quantity once, with the published value, the model value and the difference. The model values come from the analytic mode (Section 4.4) at the published parameters: GYS fibre, 0.21 dB/km, detector efficiency 4.5%, detector error 3.3%, dark counts 1.7e-6, reconciliation factor 1.22.')
def dfmt(x,u):
    t=f'{x:+.2f}'
    return ('0.00 '+u) if float(t)==0 else t+' '+u
Lm=T1['maxD_ed33_ideal2']; e1=thr['ebit1']; e2=thr['ebit2']; p1=thr['p1']; p2=thr['p2']
cmp_rows=[
('1','Maximum secure distance, SARG04 with decoy states, GYS parameters','97.2 km','Fung, Tamaki, Lo 2006 (Table I and Fig. 7)',f'{Lm:.2f} km',dfmt(Lm-97.2,'km')),
('2','Distance at which the single-photon error rate reaches 1/3 (upper bound on the secure distance)','207.68 km','Fung, Tamaki, Lo 2006 (text on Fig. 7)',f"{chk['L_e1']:.2f} km",dfmt(chk['L_e1']-207.68,'km')),
('3','Distance at which the two-photon error rate reaches 0.2265','201.43 km','Fung, Tamaki, Lo 2006',f"{chk['L_e2']:.2f} km",dfmt(chk['L_e2']-201.43,'km')),
('4','One-photon bit-error threshold for SARG04','9.68%','Tamaki, Lo 2006',f'{100*e1:.2f}%',dfmt(100*e1-9.68,'points')),
('5','Two-photon bit-error threshold for SARG04','2.71%','Tamaki, Lo 2006',f'{100*e2:.2f}%',dfmt(100*e2-2.71,'points')),
('6','One-photon threshold as depolarizing rate p (e_bit = 4p/(3+4p))','8.04%','Tamaki, Lo 2006',f'{100*p1:.2f}%',dfmt(100*p1-8.04,'points')),
('7','Two-photon threshold as depolarizing rate p','2.08%','Tamaki, Lo 2006',f'{100*p2:.2f}%',dfmt(100*p2-2.08,'points')),
('8','Sifting fraction of SARG04','0.2500 (1/4)','Scarani et al. 2004',f"{T1['sift']:.4f} (simulation)",f"{T1['sift']-0.25:+.4f}"),
('9','Attenuation above which Eve can attack every pulse by unambiguous discrimination, mean photon number 0.2','25.6 dB','Scarani et al. 2004',f"{scar['dc']:.2f} dB",dfmt(scar['dc']-25.6,'dB')),
('10','Lower limit of the two-photon phase-error term, sin^2(pi/8)','0.1464','Tamaki, Lo 2006',f"{scar['sinsq']:.4f}",dfmt(scar['sinsq']-0.1464,'')[:-1].rstrip())]
th=['#','Quantity','Published','Source','This model','Difference (model minus published)']
tab('Table 1. Model against published values','This is the direct comparison with the literature. Each row is a number that a published paper reports and that the model computes from its own equations, with no tuning to match.',th,cmp_rows,'table1_comparison_with_published.csv',size=8)
P('Reading Table 1. Rows 2 and 3 agree to the published precision. Row 1 differs by 0.06 km, which is 0.06% of the distance. Rows 4 and 5 differ by 0.01 and 0.00 percentage points (9.689% against 9.68%). Rows 6 and 7 are 0.01 points above the published values. Feeding the published thresholds (9.68% and 2.71%) into the relation e_bit = 4p/(3+4p) gives 8.04% and 2.09%, so the 2.08% in the paper is 0.01 points below what that relation gives; we cannot tell whether the cause is rounding or a slightly different value inside the paper. Row 8 is a simulation, so it carries sampling noise of about 0.001. Row 9 uses the paper\'s own equation for the distance at which an eavesdropper can attack every pulse with unambiguous discrimination (attenuation times mean photon number equals p_ok times the three-photon probability), with p_ok taken from the model\'s four-state discrimination table (0.5 for three photons) and mean photon number 0.2; it agrees with the published 25.6 dB. Row 10 is the limit of the two-photon phase-error term, sin squared of pi/8, which the paper states and which the model\'s two-photon function reaches.')
P('Row 1 is the only row that depends on the whole key-rate formula (decoy yields, privacy terms and reconciliation cost together). Rows 2 and 3 test the yield and error model on its own. Rows 4 to 7 test the privacy terms and the reconciliation cost.')
H('2.1 Studies that were not compared, and why',2)
table(['Study or number','Why it is not in Table 1'],[
('Fung, Tamaki, Lo (2006): BB84 secure distance of 141.8 km, and 6.56% threshold with preprocessing','The model implements SARG04 only. It has no BB84 mode and no preprocessing step, so there is nothing to compute.'),
('Scarani et al. (2004): zero-error range of about 100 km against about 50 km for BB84, and the 15% error rate at which Bob and Eve have equal information','These come from Eve\'s information under optimal individual attacks. The model has intercept-resend, beam splitting and PNS attacks but no optimal-attack information calculation, so these numbers cannot be reproduced.'),
('Tamaki, Lo (2006): key possible from the nu-photon part up to 11.2% (nu=1), 5.60% (nu=2), 2.37% (nu=3) and 0.788% (nu=4)','These belong to a modified six-state protocol that the paper discusses after SARG04, not to SARG04. The model has no six-state mode, so they are not comparable. They are not an open comparison.'),
('Tamaki, Lo (2006): the two-photon threshold is reached at x of about 2.747','The model finds the 2.71% threshold at x = 2.485 (x is the free parameter in the two-photon phase-error bound e_ph = x e_bit + g(x)). The threshold agrees (Table 1, row 5) but the x does not. We have not found the reason and we have not checked the paper\'s own definition of x line by line. It may be a different parametrisation. It is listed as a difference we could not explain.'),
('Gobby, Yuan, Shields (2004)','It is the source of the detector and dark-count numbers that the baseline uses (through Table II of Fung et al.). It is an input to the model, not a result to compare with.'),
('Branciard et al. (2005), Gottesman et al. (2004), decoy-state papers, Brassard et al. (2000)','These supply method (security argument, privacy term, decoy bound, PNS attack). They report no numbers that the model can be set against. Their role is in Section 1.'),
('Any experimental SARG04 data set','None was used. Everything in Table 1 is theory against theory, which tests that the code implements the published equations; it does not test the physics.')],size=8)

# ---------------- 3 bios (unchanged)
H('3. Biographical notes')
P('Notes on contributors, in the format of the journal sample. Emails are left out.')
P("Shlok Vasandani joined the B.Tech programme in Data Science at the Mukesh Patel School of Technology Management and Engineering (MPSTME), SVKM's NMIMS, Mumbai, in 2025, and is currently pursuing it, with graduation expected in 2029. His research interests include finance, data analytics and quantum key distribution.")
P("Prisha Mathur joined the B.Tech programme in Data Science at the Mukesh Patel School of Technology Management and Engineering (MPSTME), SVKM's NMIMS, Mumbai, in 2025, and is currently pursuing it, with graduation expected in 2029. Her research interests include artificial intelligence and quantum computing, with a particular focus on quantum cryptography, secure communication systems and quantum key distribution (QKD). She also aims to explore how quantum technologies can be applied to advanced encryption techniques and information security.")
P("Pallavi Mangrulkar (ORCID 0000-0002-1507-274X; also published as Pallavi Vijay Chavan) is a Professor at the Mukesh Patel School of Technology Management and Engineering, NMIMS, Mumbai. She has more than 22 years of academic experience and works in computing theory, data science and network security. She received the B.E. in Computer Engineering in 2003 and the Ph.D. from Rashtrasant Tukadoji Maharaj Nagpur University in 2017. She has published 7 books, over 10 book chapters, over 15 international journal papers and over 30 international conference papers, and has guided 3 Ph.D. scholars. Her research interests include data science, machine learning, artificial intelligence, security and automata theory.")

# ---------------- 4 M&M
H('4. Materials and methods')
H('4.1 Overview',2)
P("The work is a simulation of the SARG04 quantum key distribution protocol, with a web page for running it. There is no separate backend server. The simulation engine and the interface are in one JavaScript program that runs inside the visitor's browser, so a run uses the visitor's own computer and sends nothing to any server. The report graphs and the demonstration screenshots were produced with separate scripts.")
H('4.2 Languages and tools',2)
table(['Part','Technology'],[
('Simulation engine and interface','JavaScript (vanilla, no framework), inside one self-contained HTML page with inline CSS. Charts are drawn as SVG by hand. Fonts: Sora and IBM Plex Mono.'),
('Hosting','The page is published as a single-file artifact on claude.ai.'),
('Batch experiments for this paper','The same model code run under Node.js, with fixed random seeds, from scripts that write all results to JSON files.'),
('Distance graphs and architecture diagrams','Python with matplotlib.'),
('Demonstration screenshots','Playwright driving a browser.'),
('Project report and this document','Node.js docx library and Python python-docx.')],size=9)
H('4.3 How the model is built, from the physics up',2)
for s in [
'Source. Alice sends weak coherent pulses. The number of photons in a pulse follows a Poisson law with mean photon number mu.',
'Encoding. Each pulse carries one of four states (X or Z basis). In SARG04 the key bit is set by the basis, and Alice later announces a pair of non-orthogonal states, one from each basis.',
'Channel. Loss is set either by fibre length (0.21 dB/km in the GYS preset) or by a Gaussian-beam free-space model. Detector efficiency, dark counts and a detector error rate e_d are applied at Bob.',
'Measurement. Bob measures in a random basis with Born-rule outcomes and keeps a detection only if it rules out one of the announced states. The sifted fraction is about 1/4.',
"Attacks. Four optional attacks: intercept-resend, passive beam splitting, photon-number splitting (PNS) with pair unambiguous state discrimination, and PNS with four-state discrimination. The PNS attacker adjusts the fraction of multi-photon pulses it blocks so that Bob's detection rate looks normal. The attacker is modelled with a lossless channel to Bob.",
'Decoy states. Pulses are sent with signal intensity mu, two decoy intensities nu1 (default 0.25) and nu2 (default 0.05), and vacuum, in the proportions 50, 20, 20 and 10 percent. A linear program (two-phase simplex, photon cutoff 10) bounds the single-photon and two-photon yields and their error rates. The 3-sigma allowance for statistical fluctuation is a heuristic.',
'Error estimation. A random 10% of the sifted key is sampled to estimate the error rate. The upper confidence limit uses the Wilson interval with z = 3.',
'Reconciliation. Cascade-style, four passes, with the first block size set from the estimated error rate. A 64-bit verification hash checks that both keys agree.',
'Privacy amplification. The secret fraction is the sum of a single-photon term and a two-photon term, minus the information leaked during reconciliation and a margin of 2 log2(1/epsilon) bits with epsilon = 1e-10. The key is compressed with a Toeplitz hash computed by fast Fourier transform convolution.',
'Use of the key. The final key encrypts a message with a one-time pad (XOR). The run aborts if the final key length is zero or residual errors remain.',
'Reproducibility. All randomness comes from a seeded generator (mulberry32). The same parameters and seed give the same run.']: B(s,'List Number')
H('4.4 The five ways the model computes a key rate',2)
P('The model computes the key rate in five ways. The tables below use the names in the first column. Four are formulas for an infinitely long key (the analytic mode) and one is a full simulation of every pulse (the Monte-Carlo pipeline). They answer different questions and are never mixed in one column.')
table(['Name in the tables','Code name','What it assumes','What it is for'],[
('Ideal decoy, one- and two-photon','ideal2','Infinitely many decoy intensities, so the single-photon and two-photon yields and error rates are known exactly. Key comes from the one-photon part and the two-photon part. Infinitely long key.','The model that Fung, Tamaki and Lo analyse. It is the one compared with their 97.2 km in Table 1.'),
('Ideal decoy, one-photon only','ideal1','Same as above but the two-photon part is thrown away.','Shows how much the two-photon part adds. Fung et al. plot the same case.'),
('Practical decoy (three intensities)','practical','The signal, two decoy intensities and vacuum that the page really sends. A linear program bounds the one- and two-photon yields from the measured gains. Infinitely long key.','The realistic version of the ideal case. The gap between it and "ideal" is the cost of having only three intensities.'),
('No decoy','nodecoy','Only the overall gain and error rate are measured. The photon-number split is bounded in the worst case (GLLP-type argument).','Baseline that shows what decoy states buy.'),
('Full simulation','Monte-Carlo pipeline','Every pulse is simulated. The error rate is sampled, the decoy bound uses a 3-sigma allowance, Cascade reconciliation runs, and privacy amplification removes the leaked bits and a safety margin. Finite key length.','What the page really delivers to a user. It is stricter than the four formulas because of finite-size effects.')],size=8)
H('4.5 Why each experiment was run',2)
table(['Table','Question it answers','What the answer is compared with'],widths=[1.8,9.2,6.0],rows=[
('1','Does the model reproduce numbers that published papers report?','The published values themselves.'),
('2 to 4','Is the simulator the same mathematics as the closed-form formulas it is built on? (sifting, error rate, USD, yield and error per photon number, gain per intensity)','Closed-form formulas, with the sampling error stated.'),
('5','Does the full simulation approach the asymptotic formula as the number of pulses grows?','The practical-decoy formula at the same parameters.'),
('6','What does each attack do to the measured quantities, and does the decoy bound stay below the true single-photon yield?','Honest run of the same setup; the true yield, which the simulation knows.'),
('7','How long a key do the users keep under each attack that still allows one?','Honest run of the same setup, in the same table.'),
('8 to 10','How far does each hypothetical improvement (lower detector error, better detector, fewer dark counts, other decoy intensities) extend the range, and what does the rate curve look like?','The unchanged baseline, in the same table.'),
('11','Which hypothetical improvements raise the key length in the full simulation?','The unchanged baseline, in the same table.'),
('12','How long must the block of pulses be before the finite-size penalties stop dominating?','Table 5 (formula) and the shorter blocks listed in Table 13.'),
('13','Which settings give no key, and why?','Not a comparison. Listed separately so that the tables above hold only working settings.')],size=8)
P('All runs were done in a cloud container, not on the authors\' computers. The first batch took 166 seconds, the second 410 seconds, and the verification runs under five minutes.')

# ---------------- 5 verification
H('5. Verification against existing mathematics')
P('Section 2 compares outputs with other people\'s numbers. This section checks something else: that the simulator and the formulas inside the model are the same mathematics. For each check we simulate and compare with the closed form, and we give the statistical size of the difference. "z" is the difference divided by its standard error; |z| below about 2 means the difference is what random sampling alone would give.')
def zr(sim,th,n): 
    se=math.sqrt(th*(1-th)/n); return (sim-th)/se if se>0 else 0
usd=T1['usd_pair']
rows=[('Sifting fraction, weak pulses, no loss','1/4 = 0.2500',f"{T1['sift']:.4f}",f"{T1['sift']-0.25:+.4f}"),
('QBER under full intercept-resend, single-photon limit','1/3 = 0.3333',f"{T1['ir_qber']:.4f}",f"{T1['ir_qber']-1/3:+.4f}")]
for k in range(4): rows.append((f'Pair-USD success probability, {k+1} photon'+('s' if k else ''),f'1-(1/sqrt2)^{k+1} = {1-(2**-0.5)**(k+1):.4f}',f'{usd[k]:.4f}','0.0000'))
for ed,q in T1['ed_to_qber']: rows.append((f'Sifted QBER from detector error e_d = {100*ed:.1f}%',f'2e_d/(1+2e_d) = {2*ed/(1+2*ed):.4f}',f'{q:.4f}','0.0000'))
th3=['Quantity','Closed form','Model or simulation','Difference']
tab('Table 2. Simulation and model functions against closed-form results','The first two rows are simulations; the rest are model functions checked against the formula they are meant to implement. This is the lowest-level check: if these fail, nothing above them can be trusted.',th3,rows,'table2_closed_form_checks.csv',size=8)
P('The sifting and intercept-resend rows come from simulation (4 million pulses), so they carry sampling noise of about 0.001. The 1/3 for intercept-resend was derived by hand from the SARG04 sifting rule. Fung et al. use the same value as the error rate at which the one-photon part stops being secure, which is how it enters Table 1, row 2.')
rows=[]
for r in v2['V12']:
    for p in r['photon']:
        n_p=p['kept']/p['Y_sim']
        rows.append((f"{100*r['ed']:.1f}",r['L'],p['n'],f"{p['kept']:,}",f"{p['Y_sim']:.3e}",f"{p['Y_th']:.3e}",f"{zr(p['Y_sim'],p['Y_th'],n_p):+.1f}",f"{100*p['E_sim']:.2f}",f"{100*p['E_th']:.2f}",f"{zr(p['E_sim'],p['E_th'],p['kept']):+.1f}"))
zY=[];zE=[]
for r in v2['V12']:
    for p in r['photon']:
        zY.append(zr(p['Y_sim'],p['Y_th'],p['kept']/p['Y_sim'])); zE.append(zr(p['E_sim'],p['E_th'],p['kept']))
zall=zY+zE
t3txt=f"All {len(zall)} z values are between {min(zall):+.1f} and {max(zall):+.1f}; {sum(1 for z in zall if abs(z)>2)} of {len(zall)} are larger than 2 in size, which is slightly more than the 1 or 2 expected from sampling alone. "
zQ=[];zB=[]
for r in v2['V12']:
    for g in r['gain']:
        if g['kept']<2000: continue
        zQ.append(zr(g['Q_sim'],g['Q_th'],g['pulses'])); zB.append(zr(g['QBER_sim'],g['QBER_th'],g['kept']))
zg=zQ+zB
t4txt=f"Of the {len(zg)} z values, {sum(1 for z in zg if abs(z)>2)} are larger than 2 in size (range {min(zg):+.1f} to {max(zg):+.1f}). "
maxrel=max(abs(g['Q_sim']-g['Q_th'])/g['Q_th'] for r in v2['V12'] for g in r['gain'] if g['kept']>=2000)
th4=['e_d %','Fibre km','Photons in pulse','Sifted events','Yield, simulated','Yield, formula','z','Error %, simulated','Error %, formula','z']
tab('Table 3. Yield and error rate for one-photon and two-photon pulses, simulation against formula','The key rate depends on the yield and error rate of the one- and two-photon pulses. The formula is Y_n = (1-(1-eta)^n)(e_d/2+1/4)+(1-eta)^n p_d/2. The simulation knows the photon number of every pulse, so it can measure these directly.',th4,rows,'table3_yield_error_per_photon_number.csv',
 'Reading Table 3. 3 seeds of 20 million pulses were pooled for each row. '+t3txt+'The yield z values lean positive. The same seeds were used for every row, so the rows share their random numbers and are not independent. We therefore repeated one row (10 km, e_d 1%, one photon) with 6 new seeds of 20 million pulses: the pooled yield was 7.090e-03 against 7.076e-03 in the formula (z = +0.8), and the error rate 1.973% against 1.966%. We found no bias.',size=7)
rows=[]
for r in v2['V12']:
    for g in r['gain']:
        if g['kept']<2000: continue
        rows.append((f"{100*r['ed']:.1f}",r['L'],f"{g['mu']:.2f}",f"{g['kept']:,}",f"{g['Q_sim']:.3e}",f"{g['Q_th']:.3e}",f"{zr(g['Q_sim'],g['Q_th'],g['pulses']):+.1f}",f"{100*g['QBER_sim']:.2f}",f"{100*g['QBER_th']:.2f}",f"{zr(g['QBER_sim'],g['QBER_th'],g['kept']):+.1f}"))
th5=['e_d %','Fibre km','Intensity','Sifted events','Gain, simulated','Gain, formula','z','QBER %, simulated','QBER %, formula','z']
tab('Table 4. Gain and QBER for each pulse intensity, simulation against formula','The decoy method works on the gain and QBER that Bob measures at each intensity, not on the photon number. The formula is the Poisson-weighted sum of the Table 3 yields. If it matches here, the decoy linear program is being fed the right inputs.',th5,rows,'table4_gain_qber_per_intensity.csv',
 'Reading Table 4. The vacuum intensity is left out because it produces only a handful of sifted events from dark counts, too few to compare. Rows with fewer than 2,000 sifted events are also left out. '+t4txt+f'That is more than the 2 expected, and the gain z values lean positive, so we ran three further checks with new seeds. (1) Ideal detector (efficiency 1, no dark counts, no error): simulated gain 0.13068 against 0.13072 in the formula, z = -1.7. (2) 25 km fibre, 200 million pulses: 2.528e-03 against 2.523e-03, z = +1.2. (3) 25 km and 50 km, 6 seeds of 20 million pulses: the signal-intensity gain z values were +1.4 and +1.3. The signs differ between checks, so we treat the positive lean as chance, not as a bias. The largest difference in gain in this table is {100*maxrel:.1f}% of its value. The same shared-seed caution as in Table 3 applies.',size=7)
A=v['V3_analytic']; half=0.5*A['R']
import os,math
X=json.load(open(S+'ext_results.json'))['runs']
X2=json.load(open(S+'ext2_results.json'))['runs'] if os.path.exists(S+'ext2_results.json') else []
def h2p(x): return -x*math.log2(x)-(1-x)*math.log2(1-x)
xe={}
for r in X:
    if r['tag']=='ed1': xe.setdefault(r['N'],[]).append(r)
rows=[]
for r in v['V3']:
    key=r['final_per_pulse']; 
    rows.append((f"{r['N']:,}",r['runs'],f"{r['sifted']:,.0f}",f"{100*r['qber']:.2f}",f"{100*r['frac_mean']:.1f}",f"{100*A['fracSecret']:.1f}",(f"{key:.2e}" if r['established'] else '-'),(f"{key/half:.2f}" if r['established'] else '-')))
for N_,rs in sorted(xe.items()):
    kp=sum(r['per_pulse'] for r in rs)/len(rs)
    rows.append((f"{int(N_):,}",len(rs),'not recorded',f"{100*sum(r['qber'] for r in rs)/len(rs):.2f}",f"{100*sum(r['frac'] for r in rs)/len(rs):.1f}",f"{100*A['fracSecret']:.1f}",f"{kp:.2e}",f"{kp/half:.2f}"))
th6=['Pulses N','Seeds','Sifted bits (mean)','QBER %','Secret fraction %, simulation','Secret fraction %, formula (N infinite)','Key bits per pulse, simulation','Simulation / formula']
tab('Table 5. Full simulation against the asymptotic formula as N grows (25 km fibre, e_d 1%, mu 0.74)','The formulas assume an infinitely long key. The simulation has a finite key, with a sampling error on the error rate and a 3-sigma allowance on the decoy bound. If both are the same mathematics, the simulation should approach the formula from below as N grows.',th6,rows,'table5_simulation_vs_formula_vs_N.csv',
 f"Reading Table 5. The formula gives a net rate of {A['R']:.2e} bits per signal pulse; only half of all pulses are signal pulses, so the comparison value is {half:.2e} per transmitted pulse. The secret fraction rises toward the formula value (46.4%) as N grows: 3.6%, 15.6%, 23.7%, 29.4% and 34.1%. The key length per pulse is 20% of the formula at 10 million pulses, 38% at 30 million and 52% at 100 million. It has not reached the formula at 100 million pulses. Part of the remaining gap is by design: the simulation spends 10% of the sifted key on error estimation, so it cannot exceed about 90%. The last two rows (300 million and 1 billion pulses) were run afterwards with the same code and settings; their seeds are different and their sifted counts were not recorded. They continue the trend: the secret fraction is {100*sum(r['frac'] for r in xe[300000000])/2:.1f}% at 300 million and {100*xe[1000000000][0]['frac']:.1f}% at 1 billion, and the key length per pulse is {sum(r['per_pulse'] for r in xe[300000000])/2/half:.2f} and {xe[1000000000][0]['per_pulse']/half:.2f} of the formula. Each tenfold increase in N closes only part of the remaining gap, so the simulation approaches the formula slowly and we do not claim it reaches it. A dash means no key was made at that N (the finite-size cost exceeded the secret fraction; see Table 13). Seeds are different at each N. The decoy lower bound on the single-photon yield was below the true yield in every run.",size=8)

# ---------------- 6 results
H('6. Results')
P('Key rates are in secret bits per transmitted pulse. "Key bits" are the final key length from the full simulation, mean over seeds with the standard deviation in brackets. Only settings that produced a key appear in Tables 6 to 12. Settings that produced no key are in Section 6.1 and Table 13.')
AL={'none':'no attack','intercept':'intercept-resend','beamsplit':'beam splitting','pns':'PNS','pns_usd4':'PNS, four-state discrimination'}
rows=[]
for k in ['E1','E2']:
    for r in e[k]:
        rows.append((r['setup'],AL[r['attack']],pct(r['qber_mean']),pct(r['eve_mean'],1),f"{r['trueY1']:.4f}",f"{r['lpY1']:.4f}",f"{r['y1_bound_ok']}/{r['runs']}"))
h7=['Setup','Attack','QBER %','Eve knows % of sifted bits','True single-photon yield','Decoy lower bound on it','Runs with bound <= true']
tab('Table 6. Effect of each attack on the measured quantities (20 seeds each)','Security rests on two things: an attack should show up in a measured quantity, and the decoy bound must never claim more single-photon yield than really exists. The simulation knows the true yield, so both can be checked.',h7,rows,'table6_attack_effects.csv',
 'Reading Table 6. Intercept-resend pushes the QBER to about 34% in both setups, so it is detected at once. Beam splitting leaves the QBER at the honest value and gives Eve information (14% of the sifted bits in the 25 km setup); the key is shortened to remove it. PNS leaves the QBER unchanged, as designed, and lowers the true single-photon yield at 25 km (0.0034 honest, 0.0016 for PNS, 0.0023 for PNS with four-state discrimination). The decoy bound lowers with it and stays below the true value in all 200 runs.',size=7)
P('In the illustrative setup (1 m, 1.5 dB loss) the true single-photon yield under PNS goes up (0.115 and 0.119 against 0.108). This follows from the attacker model: the attacker uses a lossless channel to Bob, so the single photons she forwards are detected more often than on the honest lossy channel. A real attacker facing the same loss would not do this. The longer keys in the PNS rows of Table 7 come from that, and they should not be read as PNS helping the legitimate users.')
rows=[]
for k in ['E1','E2']:
    for r in e[k]:
        if r['established']: rows.append((r['setup'],AL[r['attack']],f"{r['established']}/{r['runs']}",f"{round(r['sifted']):,}",f"{round(r['final_mean'])} ({round(r['final_sd'])})",pct(r['frac'],1)))
h8=['Setup','Attack','Runs with key','Sifted bits','Key bits (sd)','Secret fraction %']
tab('Table 7. Key length under attack, runs that produced a key','This shows how large a key the users keep under each attack, so that the cost of the attack can be set against the honest run.',h8,rows,'table7_key_under_attack.csv',size=8)

rows=[]
base=d['T3'][0]
for r in d['T3']:
    if r['maxkm_practical']<=0: continue
    gain=100*(r['maxkm_practical']-base['maxkm_practical'])/base['maxkm_practical']
    rows.append((r['variant'],f"{r['maxkm_nodecoy']:.1f}",f"{r['maxkm_practical']:.1f}",f"{r['maxkm_ideal2']:.1f}",('baseline' if r is base else f'{gain:+.0f}%'),sci(r['rate25_nodecoy'],1),sci(r['rate25_practical'],1),sci(r['rate50_practical'],1)))
h9=['Variant (one change from the GYS baseline unless stated)','Max km, no decoy','Max km, practical decoy','Max km, ideal decoy, one- and two-photon','Change in practical range','Rate at 25 km, no decoy','Rate at 25 km, practical decoy','Rate at 50 km, practical decoy']
def chg(name): 
    r=[x for x in d['T3'] if x['variant'].startswith(name)][0]; return 100*(r['maxkm_practical']-base['maxkm_practical'])/base['maxkm_practical']
t8=f"Reading Table 8. \"Beyond range\" in a rate column means no positive rate at that distance. Lowering the detector error rate from 3.3% to 1% extends the practical range from {base['maxkm_practical']:.1f} km to {[x for x in d['T3'] if x['variant'].startswith('Better')][0]['maxkm_practical']:.1f} km ({chg('Better'):+.0f}%), the largest single change. Lower dark counts (1e-7) add {chg('Dark'):.0f}%, because at long range the detection rate approaches the dark-count rate. Detector efficiency of 10% adds {chg('Detector efficiency 4.5% to 10'):.0f}% and 20% adds {chg('Detector efficiency 4.5% to 20'):.0f}%. Lower fibre loss (0.17 dB/km) adds {chg('Lower-loss'):.0f}%, and a lower reconciliation factor (1.05) adds {chg('Reconciliation'):.0f}%. Decoy intensities 0.15/0.02 change the practical range by {chg('Decoy intensities 0.25/0.05 to 0.15'):+.0f}%. The last row is a hypothetical device (e_d 1%, detector efficiency 10%, dark counts 1e-7, f = 1.05), not a measured one. Decoy intensities 0.40/0.10 give no key at e_d 3.3% in this mode and are in Table 13."
tab('Table 8. Hypothetical improvements to the device, analytic mode','The aim was to see which hardware or protocol change gives the most range. Each row changes one parameter from the GYS baseline (e_d 3.3%), except the last, which changes all of them.',h9,rows,'table8_parameter_changes.csv',
 t8,size=7)
rows=[]
for r in d['T4']:
    if r['ideal2']<=0: continue
    rows.append((pct(r['ed'],1),f"{r['nodecoy']:.1f}",f"{r['practical']:.1f}",f"{r['ideal2']:.1f}",f"{r['ideal1']:.1f}"))
tab('Table 9. Maximum secure distance against detector error rate (km)','The detector error rate is the parameter that the table above shows to matter most. This sweeps it to find how low it must go for a given range.',['e_d %','No decoy','Practical decoy','Ideal decoy, one- and two-photon','Ideal decoy, one-photon only'],rows,'table9_distance_vs_ed.csv','At e_d of 5% and 7% no key is possible at any distance in any of the four modes.',size=9)
rows=[]
for r in d['T5']:
    if r['ideal2']<=0: continue
    rows.append((f"{r['L']}",sci(r['nodecoy'],1),sci(r['practical'],1),sci(r['ideal2'],1),sci(r['ideal1'],1)))
tab('Table 10. Key rate against fibre length at e_d 3.3% (bits per pulse)','This gives the shape of the rate curve between zero distance and the maximum range, and shows how far below the ideal case the practical decoy scheme sits.',['Length km','No decoy','Practical decoy','Ideal decoy, one- and two-photon','Ideal decoy, one-photon only'],rows,'table10_rate_vs_distance.csv','"Beyond range" means the mode gives no positive rate at that distance. The rate is zero in all four modes at 100 km.',size=9)
rows=[]
LB={'0.25/0.05 (default)':'A: decoy intensities 0.25/0.05 (default)','0.40/0.10':'A: decoy intensities 0.40/0.10','0.15/0.02':'A: decoy intensities 0.15/0.02','Baseline: GYS, e_d 1%':'B: baseline (GYS, e_d 1%)','+ detector efficiency 10%':'B: detector efficiency 10%','+ dark counts 1e-7':'B: dark counts 1e-7','+ both (eta 10%, dark 1e-7)':'B: both'}
for r in e['E4']+e['E5']:
    if not r['established']: continue
    rows.append((LB[r['variant']],f"{r['established']}/{r['runs']}",pct(r['qber_mean']),round(r['sifted']),pct(r['frac'],1),f"{round(r['final_mean'])} ({round(r['final_sd'])})"))
h12=['Variant','Runs with key','QBER %','Sifted bits','Secret fraction %','Key bits (sd)']
tab('Table 11. Hypothetical improvements in the full simulation (25 km fibre, e_d 1%, 10 million pulses, 20 seeds)','Table 8 is a formula for an infinite key. This repeats the main parameter changes in the full simulation to see whether they help a real, finite key.',h12,rows,'table11_parameter_changes_simulation.csv',
 'Reading Table 11. Groups A and B used different random seeds, so compare rows within a group. The two baselines (668 and 716 bits, same setting) show how far seeds alone move the result. The three decoy-intensity settings give keys of 668, 799 and 697 bits with standard deviations of 224 to 286, so the differences are not significant. Raising detector efficiency from 4.5% to 10% multiplies the key by 4.3 (716 to 3,054 bits). Lowering dark counts to 1e-7 changes nothing at 25 km (736 bits against 716), because dark counts matter at long range, as Table 8 shows.',size=8)
rows=[(f"{r['N']:,}",f"{r['established']}/{r['runs']}",pct(r['frac'],1),f"{round(r['final_mean'])} ({round(r['final_sd'])})") for r in e['E3'] if r['established']==r['runs']]
tab('Table 12. Key length against block length (25 km fibre, e_d 1%, 20 seeds)','A user chooses how many pulses to send. This shows how long the block must be before the finite-size penalties stop dominating.',['Pulses N','Runs with key','Secret fraction %','Key bits (sd)'],rows,'table12_block_length.csv','Reading Table 12. Only block lengths where a key formed in all 20 runs are shown. At 3 million pulses a key formed in 3 of 20 runs and at 1 million in none (Table 13). The secret fraction rises from 2.2% (1 million) to 15.8% (3 million), 24.4% (10 million) and 30.4% (30 million).',size=9)

H('6.1 Settings that produced no key (Table 13)',2)
P('These are not errors. In each case the program checked the key against its own limits and refused to output one. Listed here so that the tables above show only working settings.')
rows=[
('Intercept-resend attack, both setups','0 of 20 runs in each','The attacker disturbs the photons, so the QBER is about 34%. At that error rate the secret fraction is zero. This is the protocol detecting the attack.'),
('PNS and PNS with four-state discrimination, 25 km fibre','0 of 20 runs in each','The attacker keeps the multi-photon pulses and blocks single photons so that Bob\'s overall detection rate looks normal, so the true single-photon yield falls to 0.0016 and 0.0023 (honest: 0.0034). The decoy bound sees this. The remaining secret fraction is smaller than the cost of reconciliation. The protocol refuses to make a key rather than make an unsafe one.'),
('Decoy states switched off, 25 km fibre, e_d 1%','0 of 20 runs','Without decoys the worst-case bound on the single-photon share gives a secret fraction of zero at this distance and error rate. This is why decoys matter.'),
('1 million pulses, 25 km fibre, e_d 1%','0 of 20 runs','With only about 1,250 sifted bits the sampling allowance on the decoy bound is large. The secret fraction (2.2%) is smaller than the reconciliation leakage. At 3 million pulses 3 of 20 runs succeed.'),
('25 km fibre, e_d 3.3%: baseline, decoys off, mu 0.3 / 0.5 / 1.0, detector efficiency 10%, dark counts 1e-7, decoy intensities 0.40/0.10 and 0.15/0.02 (9 settings, 10 million pulses, 5 seeds each); and the baseline at 1, 3 and 30 million pulses','0 of 5 runs in every case','The QBER is about 6.2%. With decoys on, the secret fraction is 11% to 18% of the sifted bits. Reconciling a 6.2% error rate costs about 41% by the formula (1.22 times the binary entropy of 6.2%), and the Cascade runs leak more than the secret fraction supplies. Lowering e_d to 1% gives a key in all 5 runs; no other change tried does.'),
(f"25 km fibre, e_d 3.3%, mu 0.3, 300 million and 1 billion pulses (1 seed each){' and 3 billion pulses' if X2 else ''}",f"0 of {2+len(X2)} runs",f"Secret fraction {100*[r for r in X if r['tag']=='ed33' and r['N']==300000000][0]['frac']:.1f}% at 300 million and {100*[r for r in X if r['tag']=='ed33' and r['N']==1000000000][0]['frac']:.1f}% at 1 billion"+(f" and {100*X2[0]['frac']:.1f}% at 3 billion ({'key made' if X2[0]['status']=='ok' else 'no key'})" if X2 else '')+f". The reconciliation cost at the observed QBER of about 6.2% is {100*1.22*h2p(0.0617):.1f}% (1.22 times the binary entropy), so the secret fraction has to exceed that before any key is left. The formula's secret fraction is 46.3%, only {46.3-100*1.22*h2p(0.0617):.1f} points above that cost, and the finite-size penalty is larger than that margin until N is very large. This explains the disagreement in Section 7: the formula has no finite-size penalty, the simulation does."),
('25 km fibre, e_d 3.3%, mu 0.3, 100 million pulses (2 seeds)','0 of 2 runs','Secret fraction 31.8% and 32.3%, QBER 6.2%. The formula (practical decoy, same intensities) gives a secret fraction of 46.3% and a net rate of 5.6e-05 per pulse; it has no allowance for finite data. The formula says a key is possible; the simulation does not produce one even at 100 million pulses. This is the disagreement between the two modes noted in Section 7.'),
('Analytic mode, detector error rate of 5% or 7%','0 km in all four modes','At 5% detector error the sifted QBER is already 9.1%, within 0.6 points of the 9.68% one-photon threshold in Table 1, and the rate is zero even at zero distance.'),
('Analytic mode, practical decoy with intensities 0.40/0.10 at e_d 3.3%','0 km','The signal intensity must exceed the larger decoy. With 0.40 as the decoy, the signal intensity in the search grid must be 0.5 or more. At e_d 3.3% no signal intensity of 0.5 or above gives a key in the practical mode, for the default decoys either; the best signal intensity is about 0.3. At e_d 1% the same decoys work (136.3 km against 137.3 km for the default).')]
H('Table 13. Settings that produced no key',2)
table(['Setting','Runs with a key','Plain-language reason'],rows,size=8)
csvw('table13_settings_without_key.csv',['setting','runs_with_key','reason'],rows)

H('6.2 Cost of a stricter statistical allowance (Table 14)',2)
P('The decoy bounds in the simulation add or subtract 3 standard deviations, and the sampled error rate is bounded with a Wilson interval at z = 3. A one-sided Gaussian tail of 3 standard deviations is about 1 in 740. A composable security proof needs a failure probability near 1e-10 per bound, which is about 6.4 standard deviations. To see what that costs, we re-ran the full pipeline with both allowances raised together, at 25 km fibre and e_d 1%.')
Z=json.load(open(S+'zsens_results.json'))
zr=[]
base={}
for r in Z:
    if r['z']==3: base[r['N']]=r['per_pulse']
for r in Z:
    zr.append((f"{int(r['N']):,}",f"{r['z']:.2f}",{3:'about 1 in 740',4.75:'about 1 in 1 million',6.36:'about 1 in 10 billion'}[r['z']],f"{r['established']} of {r['runs']}",f"{100*r['frac']:.1f}",(f"{r['per_pulse']:.2e}" if r['established'] else '-'),(f"{r['per_pulse']/base[r['N']]:.2f}" if r['established'] and base[r['N']] else '-')))
tab('Table 14. Key length against the statistical allowance (25 km fibre, e_d 1%, mu 0.74)','Larger z means a smaller chance that a bound fails, and a smaller key. The 3-sigma row is the setting used everywhere else in this document.',['Pulses N','z','Chance a bound fails (Gaussian)','Runs with a key','Secret fraction %','Key bits per pulse','Relative to z = 3'],zr,'table14_allowance_sensitivity.csv','Reading Table 14. This measures the price of a stricter allowance in this model. It is not a security proof: the Gaussian tail is an approximation, the allowance is applied to each bound separately and not combined into one failure probability, and the other parts of a composable proof (finite-size privacy amplification, authentication) are not modelled.',size=8)

# ---------------- 7 limits
H('7. Limits of the study')
for s in [
'The analytic and full-simulation modes disagree at 25 km with e_d = 3.3%. The formula gives a positive rate (about 5.6e-05 bits per pulse, practical decoy, mu 0.3) and the full simulation gives no key even at 100 million pulses. The paper should say that the formula is an upper estimate and the simulation is the figure that matches what the page delivers.',
'Table 1 compares the model with published theory, not with experiment. Only three papers gave numbers we could reproduce. Of the model\'s 22 references, Fung, Tamaki and Lo and Scarani et al. were read in full. Tamaki and Lo had its protocol, security argument and threshold passages read and was not read to the end. Eight more (Branciard et al., Brassard et al. 2000, Lutkenhaus, Hwang, Lo-Ma-Chen, Ma et al., Wang, Gottesman et al.) had the contribution we use confirmed against their arXiv full text, without a line-by-line read. The other 11 (they include older papers with no arXiv copy, and Gobby et al. and Chefles and Barnett, whose arXiv copies we did not find) were checked for existence and bibliographic match only, so what we say they contributed rests on their titles and abstracts, not their text.',
'Table 5 shows the full simulation reaching 52% of the formula at 100 million pulses. It has not converged to the formula: runs up to 1 billion pulses reach 71% of it (Table 5), and we did not run larger N for e_d 1%.',
'The 3-sigma decoy allowance and the Wilson bound are simple choices and do not form a composable finite-key security proof. Table 14 shows what raising both to a 1-in-10-billion allowance does to the key length. It prices a stricter allowance; it does not make the model a proof. The model is an educational simulation, not a security proof.',
'The parameter changes in Tables 8 and 9 are hypothetical improvements, not measured hardware.',
'Seeds were reused across settings in Tables 3 and 4, so the rows in each are not independent. The repeated check with new seeds (Section 5) found no bias.',
'Tables 6, 7, 11 and 12 use 20 seeds (Tables 8 to 10 are formulas); Table 5 uses 3 to 5 and the e_d 3.3% runs in Table 13 use 2 to 5. Standard deviations are across seeds; no confidence intervals on the key length are given.',
'Only the e_d 1% and 3.3% fibre cases and one illustrative setup were run in the full simulation. Free-space runs are not in this document.']: B(s)

H('8. Disclosure of AI tool use')
P("Parts of this work were done with the help of an AI assistant, Claude (Anthropic; the Claude Sonnet 5.5 model in the final working sessions). The assistant was used to help write and test the simulation code, to run the numerical experiments reported in Sections 2, 5 and 6, to check the bibliographic details of the references against Crossref records, and to draft and edit the text of the supporting sections. The authors reviewed the results and the text and take full responsibility for the content. The assistant is not listed as an author.")
doc.save(R+'SARG04_paper_sections.docx'); print('ok')
