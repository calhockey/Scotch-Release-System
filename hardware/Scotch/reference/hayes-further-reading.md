# Hayes ENCE461 notes: further reading

Every link and further-reading entry in Dr Michael P. Hayes, *ENCE461 Embedded Systems II Lecture Notes: High-Speed Digital Design* v62 (`ENCE461_High_Speed_Digital_Design_Hayes.pdf` in this folder). Page numbers are PDF pages. URLs are taken from the PDF's own hyperlinks, so they are complete even where the printed text wraps.

Status key: **live** = opened 2026-12-20 and the file is there. **moved** = the original link is dead; the replacement is given. **dead** = tried 2026-12-25 and not there. Every link was tried on 2026-12-25 for the board v0.3 review.

## Ch 4 CMOS inverter (p30, Further reading)
- J. Stiles, KU handouts: CMOS inverter and its transfer function. **live** http://www.ittc.ku.edu/~jstiles/312/handouts/Binder1.pdf
- *Logic Guide*, TI, 2009: logic families and options (buffered outputs, partial power-down, hot insertion, bus-hold). **live** https://www.ti.com/lit/an/sdyu001z/sdyu001z.pdf

## Ch 5 CMOS inputs / ESD (p34, Further reading)
- *Latch-up, ESD, and other phenomena*, TI SLYA014, 2000: in-depth ESD and latch-up. **moved** (notes link to ti.com.cn) https://www.ti.com/lit/an/slya014/slya014.pdf
- *Electrically Induced Damage to Standard Linear ICs*, Analog Devices AN-397, 2012. **live** https://www.analog.com/media/en/technical-documentation/application-notes/AN-397.pdf
- *Application Hints for Transient Voltage Suppression Diode Circuits*, onsemi AND8230/D, 2009: robust interfaces and back-drive protection. **live** https://www.onsemi.com/pub/Collateral/AND8230-D.PDF

## Ch 7 Logic levels (p58, Further reading)
- *Designing with Logic*, E. Haselhoff, TI SDYA009C, 1997. **live** https://www.ti.com/lit/an/sdya009c/sdya009c.pdf
- *Low Voltage Logic Devices*, P. Forstner, TI SCVAE01A, 1997. Link is **dead** (404); search ti.com by title. https://www.ti.com/lit/an/scvae01a/scvae01a.pdf
- *Interfacing Between LVPECL, VML, CML, and LVDS Levels*, TI SLLA120, 2002. **live** https://www.ti.com/lit/an/slla120/slla120.pdf
- *Sorting through the low voltage logic maze*, Philips/NXP AN10156. **moved** (the Philips host is dead) copy at https://www.hep.ucl.ac.uk/~mp/ELECTRONICS/Philips_LV-interfacing-AN10156.pdf
- *How to Select Little Logic*, TI SCYA049, 2010. **live** https://www.ti.com/lit/an/scya049/scya049.pdf
- *Understanding and Interpreting Standard-Logic Data Sheets*, TI SZZA036B, 2003. **live** https://www.ti.com/lit/an/szza036b/szza036b.pdf
- *Logic Guide*, TI SDYU001Z (same as Ch 4). **live** https://www.ti.com/lit/an/sdyu001z/sdyu001z.pdf
- *Understanding Schmitt Triggers*, TI SCEA046, 2011. **live** https://www.ti.com/lit/an/scea046/scea046.pdf
- All About Circuits, Vol 4 Ch 3 §10 (logic levels). **live** http://www.allaboutcircuits.com/vol_4/chpt_3/10.html

## Ch 8 CMOS switching (p72, Further reading)
- *A First Approach to IBIS Models: What They Are and How They Are Generated*, M. Casamayor, Analog Devices, 2004. The notes call it AN-175 and give no link; the ADI note with this title is AN-715, so search analog.com for AN-715.

## Ch 10 Power supply decoupling I (p88, Further reading)
- *High Speed Analog Design and Application Seminar*, TI SLYP173. See p.22 for good and bad decoupling-cap placement. **live** https://www.ti.com/lit/ml/slyp173/slyp173.pdf

## Ch 11 Power supply decoupling II (p98, Further reading)
- *AN 583: Designing Power Isolation Filters with Ferrite Beads for Altera FPGAs*, Altera/Intel, 2009: summary of ferrite-bead use. **Could not be opened** 2026-12-25: https://cdrdv2-public.intel.com/654404/an583.pdf (listed at https://docs.altera.com/v/u/docs/654404/an-583-designing-power-isolation-filters-with-ferrite-beads-for-fpgas)
- *Ferrite Beads Demystified*, Analog Devices, 2016: beads as low-pass filters for supply filtering. **live** https://www.analog.com/en/analog-dialogue/articles/ferrite-beads-demystified.html

## Ch 12 Crosstalk (margin notes)
- p102, slots in ground planes (return current detour): **live** https://incompliancemag.com/article/slots-in-gnd-planes/
- p102, split planes and microstrip crossing: **live** https://www.signalintegrityjournal.com/articles/692-split-planes-and-what-happens-when-microstrip-signals-cross-them
- p105, devices that can't tolerate slow input edges (series-R edge slowing caveat), TI SCBA004D. **live** https://www.ti.com/lit/an/scba004d/scba004d.pdf

## Ch 13 PCBs / stackup
- p110 margin, PCB stack-up tech tip (Henry Ott): http://www.hottconsultants.com/techtips/pcb-stack-up-1.html (now forwards to an unfamiliar domain, so don't rely on what is there)
- p112 Further reading, EMC case study converting a 4-layer design to 2 layers to cut cost: **live** https://emcfastpass.com/emc-cost-reduction/

## Ch 15 Transmission line reflections (p132, Further reading, books only)
- H. Johnson & M. Graham, *High-Speed Digital Design: A Handbook of Black Magic*, Prentice Hall, 1993.
- H. Johnson & M. Graham, *High-Speed Signal Propagation: Advanced Black Magic*, Prentice Hall, 2003.
- D. Dearholt & W. McSpadden, *Electromagnetic Wave Propagation*, McGraw-Hill, 1973.
- S. Ramo, J. Whinnery & T. van Duzer, *Fields and Waves in Communication Electronics*, Wiley, 1965.
- J. Davis, *High-Speed Digital System Design*, Morgan & Claypool, 2006.

## Ch 16 Termination (p147, Further reading)
- *DDR SDRAM termination*, Fairchild MS-6500, 1999. **dead** http://www.fairchildsemi.com/ms/MS/MS-6500.pdf (Fairchild is now onsemi)
- *Termination techniques for high speed buses*, EDN, 1998. **dead** http://www.ednmag.com/reg/1998/021698/04df_04.htm (listed twice in the notes)
- *Differential termination (common-mode requirements)*, H. Johnson, EDN. **live** http://www.sigcon.com/Pubs/edn/DifferentialTermination.htm
- *Differential termination*, National AN-903. **moved**: now TI SNLA034 **live** https://www.ti.com/lit/an/snla034/snla034.pdf (was http://www.national.com/an/AN/AN-903.pdf)
- *LVDS termination*, National LVDS pages. **moved**: now in TI's *LVDS Owner's Manual* SNLA187 **live** https://www.ti.com/lit/ug/snla187/snla187.pdf (was http://www.national.com/appinfo/lvds/0,1798,100,00.html)
- Books: T. Granberg, *Handbook of Digital Techniques for High-Speed Design*, Prentice Hall, 2004. E. Bogatin, *Signal Integrity Simplified*, Prentice Hall, 2004 (easy read, good summary). M. Montrose, *EMC and the Printed Circuit Board*, IEEE Press, 1998. M. Montrose, *Printed Circuit Board Design Techniques for EMC Compliance*, IEEE Press, 1996. D. Brooks, *Signal Integrity Issues and Printed Circuit Board Design*, Prentice Hall, 2003 (Ch 10). S. Thierauf, *High-Speed Circuit Board Signal Integrity*, Artech House, 2004.

## Ch 17 Differential signals (margin note)
- p154, differential microstrip impedance calculator (Altium): **live** https://resources.altium.com/p/differential-microstrip-impedance-calculator

## Ch 18 Clock generation (p164, Further reading)
- UTS lecture 4, crystal oscillator design example and theory. **dead** http://services.eng.uts.edu.au/pmcl/de/Downloads/Lecture04.pdf
- Microchip AN826, *Crystal Oscillator Basics and Crystal Selection*. **live** https://ww1.microchip.com/downloads/en/appnotes/00826a.pdf

## Most relevant to the Scotch boards
- ESD on ARM/FIRE and USB: Ch 5 (SLYA014, AND8230).
- Decoupling the ESP32-S3, E22 and TPS63802: Ch 10 SLYP173 p.22, Ch 11 ferrite-bead notes.
- Ground-plane slots and stack-up for the 2-layer layout: Ch 12 margin links, Ch 13 emcfastpass case study and Ott stack-up tip.
