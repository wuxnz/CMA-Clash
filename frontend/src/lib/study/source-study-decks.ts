// SPDX-FileCopyrightText: 2026 CMA Clash contributors
//
// SPDX-License-Identifier: MPL-2.0

// CMA and EKG study decks. Generated from classquiz/seed/flashcards/<slug>.json by
// scripts/generate_study_decks_ts.py: the same files drive the seed study guides, quizzes,
// flashcards, and practice tests. Do not edit by hand: change the JSON and regenerate.
//
// t = question, d = answer, c = category index, w = three wrong answers,
// qd and qw = quiz and practice answers, e = explanation, u = official reference URL, s = reference name.

import type { TestCard } from './diabetes-test-2nd-half';

export interface StudyDeck {
	slug: string;
	cert: 'ekg' | 'ccma';
	title: string;
	label: string;
	lede: string;
	categories: string[];
	cards: TestCard[];
}

export const STUDY_DECKS: StudyDeck[] = [
	{
		slug: 'ekg-heart-conduction-study',
		cert: 'ekg',
		title: 'Heart, Blood Flow & Conduction Study Guide (Handout)',
		label: 'EKG: Heart, Blood Flow & Conduction (Handout)',
		lede: 'Heart chambers, valves, blood flow, blood groups, and the conduction system from the EKG binder.',
		categories: [
			'Heart anatomy and blood flow',
			'Blood and blood groups',
			'Conduction system',
			'Depolarization and the ECG waves'
		],
		cards: [
			{
				t: 'Which chamber of the heart receives oxygen-poor blood returning from the body?',
				d: 'The right atrium',
				c: 0,
				w: ['The left atrium', 'The right ventricle', 'The left ventricle'],
				qd: 'The right atrium',
				qw: ['The left atrium', 'The right ventricle', 'The left ventricle'],
				e: 'Oxygen-poor blood returns through the superior and inferior venae cavae into the right atrium. From there it passes through the tricuspid valve into the right ventricle.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Which valve separates the right atrium from the right ventricle?',
				d: 'The tricuspid valve',
				c: 0,
				w: ['The mitral valve', 'The pulmonary valve', 'The aortic valve'],
				qd: 'The tricuspid valve',
				qw: ['The mitral valve', 'The pulmonary valve', 'The aortic valve'],
				e: 'The tricuspid valve sits between the right atrium and right ventricle and keeps blood from flowing backward. The mitral valve does the same job on the left side of the heart.',
				u: 'https://www.nhlbi.nih.gov/health/heart/blood-flow',
				s: 'NHLBI: How the Heart Works, How Blood Flows through the Heart'
			},
			{
				t: 'After blood leaves the right ventricle, where does it go next?',
				d: 'Through the pulmonary valve to the lungs',
				c: 0,
				w: [
					'Through the aortic valve to the body',
					'Back into the right atrium to refill',
					'Through the mitral valve to the left atrium'
				],
				qd: 'Through the pulmonary valve to the lungs',
				qw: [
					'Through the aortic valve to the body',
					'Back into the right atrium to refill',
					'Through the mitral valve to the left atrium'
				],
				e: 'The right ventricle pumps oxygen-poor blood through the pulmonary valve toward the lungs. Oxygen-rich blood then returns to the left atrium.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'Which chamber pumps oxygen-rich blood through the aortic valve to the rest of the body?',
				d: 'The left ventricle',
				c: 0,
				w: ['The right ventricle', 'The left atrium', 'The right atrium'],
				qd: 'The left ventricle',
				qw: ['The right ventricle', 'The left atrium', 'The right atrium'],
				e: 'The left ventricle receives oxygen-rich blood through the mitral valve and ejects it through the aortic valve. Open RN notes it is slightly larger than the right ventricle because it pumps to the whole body.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'What is the main job of the heart valves?',
				d: 'To keep blood moving in one direction',
				c: 0,
				w: [
					'To produce the electrical impulse for each beat',
					'To add oxygen to blood as it passes through',
					'To store extra blood between heartbeats'
				],
				qd: 'To keep blood moving in one direction',
				qw: [
					'To produce the electrical impulse for each beat',
					'To add oxygen to blood as it passes through',
					'To store extra blood between heartbeats'
				],
				e: 'Heart valves open to let blood move forward and close to prevent backflow. NHLBI describes the four valves as controlling the direction of blood flow through the chambers.',
				u: 'https://www.nhlbi.nih.gov/health/heart/blood-flow',
				s: 'NHLBI: How the Heart Works, How Blood Flows through the Heart'
			},
			{
				t: 'Which two chambers are the upper chambers that collect blood entering the heart?',
				d: 'The right and left atria',
				c: 0,
				w: [
					'The right and left ventricles',
					'The aorta and pulmonary artery',
					'The superior and inferior venae cavae'
				],
				qd: 'The right and left atria',
				qw: [
					'The right and left ventricles',
					'The aorta and pulmonary artery',
					'The superior and inferior venae cavae'
				],
				e: 'The two atria sit on top and collect blood as it returns to the heart. The two ventricles below them pump blood out to the lungs and the body.',
				u: 'https://www.nhlbi.nih.gov/health/heart/anatomy',
				s: 'NHLBI: How the Heart Works, What the Heart Looks Like'
			},
			{
				t: 'How many chambers and valves does the heart have?',
				d: 'Four chambers and four valves',
				c: 0,
				w: [
					'Four chambers and three valves',
					'Two chambers and four valves',
					'Two chambers and two valves'
				],
				qd: 'Four chambers and four valves',
				qw: [
					'Four chambers and three valves',
					'Two chambers and four valves',
					'Two chambers and two valves'
				],
				e: 'The heart has two atria and two ventricles, and NHLBI notes it has four valves. The valves keep blood flowing forward through the chambers.',
				u: 'https://www.nhlbi.nih.gov/health/heart/blood-flow',
				s: 'NHLBI: How the Heart Works, How Blood Flows through the Heart'
			},
			{
				t: 'Which artery carries oxygen-rich blood from the left ventricle to the body?',
				d: "The aorta, the body's largest artery",
				c: 0,
				w: [
					'The pulmonary artery, which leads to the lungs',
					'The superior vena cava',
					'The pulmonary vein'
				],
				qd: "The aorta, the body's largest artery",
				qw: [
					'The pulmonary artery, which leads to the lungs',
					'The superior vena cava',
					'The pulmonary vein'
				],
				e: 'The left ventricle ejects blood through the aortic valve into the aorta. The pulmonary artery instead carries oxygen-poor blood from the right ventricle toward the lungs.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'Which blood vessels carry oxygen-rich blood from the lungs back to the heart?',
				d: 'The pulmonary veins',
				c: 1,
				w: ['The pulmonary arteries', 'The venae cavae', 'The coronary sinus'],
				qd: 'The pulmonary veins',
				qw: ['The pulmonary arteries', 'The venae cavae', 'The coronary sinus'],
				e: 'After blood is oxygenated in the lungs, it returns to the left atrium through the pulmonary veins. They are the main exception to the rule that veins carry oxygen-poor blood.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What is the ABO blood type of a person whose red cells carry neither the A nor the B antigen?',
				d: 'Type O',
				c: 1,
				w: ['Type AB', 'Type A', 'Type B'],
				qd: 'Type O',
				qw: ['Type AB', 'Type A', 'Type B'],
				e: 'Group O red cells lack both A and B antigens because the O allele leaves the precursor H antigen unmodified. Group AB cells carry both antigens.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2267/',
				s: 'NCBI Bookshelf (Blood Groups and Red Cell Antigens): The ABO Blood Group'
			},
			{
				t: 'Which antibodies are found in the plasma of a person with blood group O?',
				d: 'Both anti-A and anti-B',
				c: 1,
				w: ['Anti-A but not anti-B', 'Anti-B but not anti-A', 'Neither anti-A nor anti-B'],
				qd: 'Both anti-A and anti-B',
				qw: ['Anti-A but not anti-B', 'Anti-B but not anti-A', 'Neither anti-A nor anti-B'],
				e: 'People naturally make antibodies against the ABO antigens they lack. Group O people lack both antigens, so their plasma carries both anti-A and anti-B, while group AB plasma has neither.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2267/',
				s: 'NCBI Bookshelf (Blood Groups and Red Cell Antigens): The ABO Blood Group'
			},
			{
				t: "Why must donor red cells be matched to the patient's ABO antigens before a transfusion?",
				d: "The patient's immune system attacks red cells with foreign antigens",
				c: 1,
				w: [
					"Mismatched cells release toxins that slowly damage the patient's kidneys",
					'Foreign antigens make the donor blood clot inside the bag',
					'Mismatched cells are filtered out before they reach the heart'
				],
				qd: "The patient's immune system attacks red cells with foreign antigens",
				qw: [
					"Mismatched cells release toxins that slowly damage the patient's kidneys",
					'Foreign antigens make the donor blood clot inside the bag',
					'Mismatched cells are filtered out before they reach the heart'
				],
				e: "Blood group antigens are surface markers on red cells. A patient's immune system will attack transfused red cells whose antigens differ from its own, so matching is essential for a safe transfusion.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2264/',
				s: 'NCBI Bookshelf (Blood Groups and Red Cell Antigens): Blood Group Antigens Are Surface Markers'
			},
			{
				t: 'Which ABO group has both A and B antigens and neither anti-A nor anti-B antibodies?',
				d: 'Blood group AB',
				c: 1,
				w: ['Blood group O', 'Blood group A1', 'Blood group B'],
				qd: 'Blood group AB',
				qw: ['Blood group O', 'Blood group A1', 'Blood group B'],
				e: 'Group AB red cells carry both A and B antigens, so the plasma has neither anti-A nor anti-B. Dean notes that group AB is the least common ABO group.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2267/',
				s: 'NCBI Bookshelf (Blood Groups and Red Cell Antigens): The ABO Blood Group'
			},
			{
				t: 'Which ABO group is the most common in most populations?',
				d: 'Group O',
				c: 1,
				w: ['Group AB', 'Group A', 'Group B'],
				qd: 'Group O',
				qw: ['Group AB', 'Group A', 'Group B'],
				e: 'Dean reports that group O is the most common ABO phenotype in most populations. Frequencies still vary between ethnic groups.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2267/',
				s: 'NCBI Bookshelf (Blood Groups and Red Cell Antigens): The ABO Blood Group'
			},
			{
				t: 'What kind of molecule are the A and B red cell antigens?',
				d: 'Sugars attached to the red cell surface',
				c: 1,
				w: [
					'Proteins dissolved in the plasma around each cell',
					'Fats stored inside the red cell',
					'Hormones released by the bone marrow'
				],
				qd: 'Sugars attached to the red cell surface',
				qw: [
					'Proteins dissolved in the plasma around each cell',
					'Fats stored inside the red cell',
					'Hormones released by the bone marrow'
				],
				e: 'Blood group antigens are surface markers on the red cell membrane and can be sugars or proteins. The antigens of the ABO system are sugars.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2264/',
				s: 'NCBI Bookshelf (Blood Groups and Red Cell Antigens): Blood Group Antigens Are Surface Markers'
			},
			{
				t: "Which structure is the heart's natural pacemaker?",
				d: 'The sinoatrial (SA) node',
				c: 2,
				w: ['The atrioventricular (AV) node', 'The bundle of His', 'The Purkinje fibers'],
				qd: 'The sinoatrial (SA) node',
				qw: ['The atrioventricular (AV) node', 'The bundle of His', 'The Purkinje fibers'],
				e: 'The SA node in the right atrium starts each normal heartbeat. Its intrinsic rate of 60 to 100 beats per minute sets normal sinus rhythm.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK459238/',
				s: 'NCBI Bookshelf (StatPearls): Physiology, Sinoatrial Node'
			},
			{
				t: 'What is the intrinsic firing rate of the SA node?',
				d: '60 to 100 beats per minute',
				c: 2,
				w: [
					'40 to 60 beats per minute',
					'20 to 40 beats per minute',
					'100 to 150 beats per minute'
				],
				qd: '60 to 100 beats per minute',
				qw: [
					'40 to 60 beats per minute',
					'20 to 40 beats per minute',
					'100 to 150 beats per minute'
				],
				e: 'At rest, SA node cells depolarize at an intrinsic rate of 60 to 100 beats per minute, which is considered a normal heart rate. Lower pacemakers take over only if the SA node slows or fails.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK459238/',
				s: 'NCBI Bookshelf (StatPearls): Physiology, Sinoatrial Node'
			},
			{
				t: 'If the SA node fails, at what rate does the AV node usually pace the heart?',
				d: '40 to 60 beats per minute',
				c: 2,
				w: [
					'60 to 100 beats per minute',
					'20 to 40 beats per minute',
					'Above 150 beats per minute'
				],
				qd: '40 to 60 beats per minute',
				qw: [
					'60 to 100 beats per minute',
					'20 to 40 beats per minute',
					'Above 150 beats per minute'
				],
				e: 'The AV node has an intrinsic rate of about 40 to 60 beats per minute. A rhythm from this backup pacemaker is called a junctional escape rhythm.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK557664/',
				s: 'NCBI Bookshelf (StatPearls): Atrioventricular Node'
			},
			{
				t: 'What is the intrinsic rate of the ventricular (Purkinje) pacemaker cells?',
				d: '20 to 40 beats per minute',
				c: 2,
				w: [
					'40 to 60 beats per minute',
					'60 to 100 beats per minute',
					'100 to 120 beats per minute'
				],
				qd: '20 to 40 beats per minute',
				qw: [
					'40 to 60 beats per minute',
					'60 to 100 beats per minute',
					'100 to 120 beats per minute'
				],
				e: 'Open RN notes the Purkinje fibers will pace the heart at 20 to 40 beats per minute when higher pacemakers fail. Such a slow rate often lowers cardiac output.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'What is the normal order of the electrical conduction pathway?',
				d: 'SA node, AV node, bundle of His, bundle branches, Purkinje fibers',
				c: 2,
				w: [
					'AV node, SA node, bundle branches, bundle of His, Purkinje fibers',
					'SA node, bundle of His, AV node, Purkinje fibers, bundle branches',
					'Purkinje fibers, bundle branches, bundle of His, AV node, SA node'
				],
				qd: 'SA node, AV node, bundle of His, bundle branches, Purkinje fibers',
				qw: [
					'AV node, SA node, bundle branches, bundle of His, Purkinje fibers',
					'SA node, bundle of His, AV node, Purkinje fibers, bundle branches',
					'Purkinje fibers, bundle branches, bundle of His, AV node, SA node'
				],
				e: 'The impulse begins in the SA node, slows briefly in the AV node, then continues through the bundle of His and the Purkinje fibers to trigger ventricular contraction. This sequence produces a coordinated heartbeat.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK507715/',
				s: 'NCBI Bookshelf (StatPearls): Junctional Rhythm'
			},
			{
				t: 'Why does conduction slow briefly at the AV node?',
				d: 'To let the atria finish emptying before the ventricles contract',
				c: 2,
				w: [
					'To let the SA node recharge before the next beat begins',
					'To give the Purkinje fibers enough time to fire a second impulse',
					'To allow the coronary arteries to refill with blood first'
				],
				qd: 'To let the atria finish emptying before the ventricles contract',
				qw: [
					'To let the SA node recharge before the next beat begins',
					'To give the Purkinje fibers enough time to fire a second impulse',
					'To allow the coronary arteries to refill with blood first'
				],
				e: 'The pause at the AV node lets atrial contraction fill the ventricles before ventricular depolarization starts. On the ECG this delay is part of the PR interval.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK557664/',
				s: 'NCBI Bookshelf (StatPearls): Atrioventricular Node'
			},
			{
				t: 'Which conduction structure carries impulses from the AV node into the interventricular septum?',
				d: 'The bundle of His',
				c: 2,
				w: ['The SA node', 'The Purkinje fibers', 'The internodal pathways'],
				qd: 'The bundle of His',
				qw: ['The SA node', 'The Purkinje fibers', 'The internodal pathways'],
				e: 'The bundle of His leaves the AV node and runs into the ventricular septum, where it divides into the right and left bundle branches. Damage here can block conduction to the ventricles.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK507715/',
				s: 'NCBI Bookshelf (StatPearls): Junctional Rhythm'
			},
			{
				t: 'What happens when a lower pacemaker site fires faster than the SA node?',
				d: 'The faster site takes over as the dominant pacemaker',
				c: 2,
				w: [
					'The SA node speeds up to match the rate of the lower site',
					'The two sites cancel each other out on the ECG',
					'The heart stops until the SA node fires again'
				],
				qd: 'The faster site takes over as the dominant pacemaker',
				qw: [
					'The SA node speeds up to match the rate of the lower site',
					'The two sites cancel each other out on the ECG',
					'The heart stops until the SA node fires again'
				],
				e: "Each pacemaker region has its own intrinsic rate, and the fastest one normally controls the heart. If the SA node slows below another site's rate, that site assumes control.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK507715/',
				s: 'NCBI Bookshelf (StatPearls): Junctional Rhythm'
			},
			{
				t: 'What is the main role of the Purkinje fibers?',
				d: 'Spreading the impulse quickly through the ventricular walls',
				c: 2,
				w: [
					'Starting each normal heartbeat in the right atrium',
					'Holding the impulse back long enough for the atria to finish emptying',
					'Carrying blood to the conduction system'
				],
				qd: 'Spreading the impulse quickly through the ventricular walls',
				qw: [
					'Starting each normal heartbeat in the right atrium',
					'Holding the impulse back long enough for the atria to finish emptying',
					'Carrying blood to the conduction system'
				],
				e: 'Purkinje fibers deliver the impulse rapidly through the ventricles so both contract together. Open RN notes they can also act as a last backup pacemaker at 20 to 40 beats per minute.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'Where does the heartbeat start in a junctional rhythm?',
				d: 'In the AV node or bundle of His',
				c: 2,
				w: [
					'In the SA node at a faster rate',
					'In the Purkinje fibers of the ventricles',
					'In several areas of the atria at once'
				],
				qd: 'In the AV node or bundle of His',
				qw: [
					'In the SA node at a faster rate',
					'In the Purkinje fibers of the ventricles',
					'In several areas of the atria at once'
				],
				e: 'A junctional rhythm originates in the AV node or His bundle at the junction of the atria and ventricles. It usually appears when the SA node slows or fails.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK507715/',
				s: 'NCBI Bookshelf (StatPearls): Junctional Rhythm'
			},
			{
				t: 'What does depolarization of a heart muscle cell trigger?',
				d: 'Contraction of the heart muscle',
				c: 3,
				w: [
					'Relaxation and refilling of the chamber',
					'Closing of the heart valves',
					'Repolarization of the SA node'
				],
				qd: 'Contraction of the heart muscle',
				qw: [
					'Relaxation and refilling of the chamber',
					'Closing of the heart valves',
					'Repolarization of the SA node'
				],
				e: 'Depolarization is the electrical activation of cardiac cells, and it leads to mechanical contraction. Repolarization is the recovery that lets the cells reset before the next beat.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'Which ECG event represents depolarization of the atria?',
				d: 'The P wave',
				c: 3,
				w: ['The QRS complex', 'The T wave', 'The U wave'],
				qd: 'The P wave',
				qw: ['The QRS complex', 'The T wave', 'The U wave'],
				e: 'The P wave records atrial depolarization, which leads to atrial contraction. The QRS complex that follows records ventricular depolarization.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Which ECG event represents ventricular repolarization?',
				d: 'The T wave',
				c: 3,
				w: ['The P wave', 'The PR interval', 'The QRS complex'],
				qd: 'The T wave',
				qw: ['The P wave', 'The PR interval', 'The QRS complex'],
				e: 'The T wave follows the QRS complex and shows the ventricles recovering electrically. The P wave and the QRS complex both record depolarization, not recovery.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What does the QRS complex represent?',
				d: 'Depolarization of the ventricles',
				c: 3,
				w: [
					'Repolarization of the ventricles',
					'Depolarization of the atria',
					'Delay of the impulse in the AV node'
				],
				qd: 'Depolarization of the ventricles',
				qw: [
					'Repolarization of the ventricles',
					'Depolarization of the atria',
					'Delay of the impulse in the AV node'
				],
				e: 'The QRS complex records ventricular depolarization as the impulse spreads through the ventricles. Ventricular contraction follows this electrical event.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What does the PR interval represent?',
				d: 'Time for the impulse to travel from the atria through the AV node',
				c: 3,
				w: [
					'Time for the ventricles to depolarize and contract',
					'Time for the ventricles to recover electrically after each heartbeat',
					'Time between two consecutive QRS complexes'
				],
				qd: 'Time for the impulse to travel from the atria through the AV node',
				qw: [
					'Time for the ventricles to depolarize and contract',
					'Time for the ventricles to recover electrically after each heartbeat',
					'Time between two consecutive QRS complexes'
				],
				e: 'The PR interval runs from the start of the P wave to the start of the QRS complex. Open RN notes that a PR that is too long means a conduction problem between the SA node and AV node.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			}
		]
	},
	{
		slug: 'ekg-leads-placement-study',
		cert: 'ekg',
		title: 'Electrodes, Leads & Heart Walls Study Guide (Handout)',
		label: 'EKG: Electrodes, Leads & Heart Walls (Handout)',
		lede: '10 electrodes, 12 leads, U.S. color codes, chest lead landmarks, and which leads view each wall.',
		categories: [
			'12-lead basics',
			'Limb electrodes and colors',
			'Chest lead placement',
			'Heart walls and lead views',
			'Telemetry (5-lead) placement'
		],
		cards: [
			{
				t: 'How many electrodes are used to record a standard 12-lead ECG?',
				d: '10 electrodes',
				c: 0,
				w: ['12 electrodes', '6 electrodes', '5 electrodes'],
				qd: '10 electrodes',
				qw: ['12 electrodes', '6 electrodes', '5 electrodes'],
				e: 'StatPearls describes the 12-lead ECG as organized into ten wires: four limb electrodes and six chest electrodes. Some leads share electrodes, so 10 electrodes produce 12 views.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Why are there 12 leads when only 10 electrodes are used?',
				d: 'Some leads are calculated from the same electrodes',
				c: 0,
				w: [
					'Two electrodes record two leads at the same time',
					"The machine adds two leads from the patient's pulse",
					'Two leads come from the ground electrode alone'
				],
				qd: 'Some leads are calculated from the same electrodes',
				qw: [
					'Two electrodes record two leads at the same time',
					"The machine adds two leads from the patient's pulse",
					'Two leads come from the ground electrode alone'
				],
				e: 'The limb electrodes are combined in different pairs to make the six limb leads, and the six chest electrodes give the six precordial leads. That is how 10 electrodes yield 12 views.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Which three leads are the standard bipolar limb leads?',
				d: 'Leads I, II, and III',
				c: 0,
				w: ['Leads aVR, aVL, and aVF', 'Leads V1, V2, and V3', 'Leads V4, V5, and V6'],
				qd: 'Leads I, II, and III',
				qw: ['Leads aVR, aVL, and aVF', 'Leads V1, V2, and V3', 'Leads V4, V5, and V6'],
				e: 'Leads I, II, and III each compare two limb electrodes. The augmented leads aVR, aVL, and aVF instead use one limb electrode as the positive pole.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2214/',
				s: 'NCBI Bookshelf (Cardiology Explained): The Electrocardiogram'
			},
			{
				t: 'Which electrodes does lead II compare?',
				d: 'Right arm and left leg',
				c: 0,
				w: ['Right arm and left arm', 'Left leg and left arm', 'Right leg and left arm'],
				qd: 'Right arm and left leg',
				qw: ['Right arm and left arm', 'Left leg and left arm', 'Right leg and left arm'],
				e: 'Cardiology Explained lists lead I as right arm to left arm, lead II as right arm to left leg, and lead III as left leg to left arm. Lead II is often used as the rhythm strip.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2214/',
				s: 'NCBI Bookshelf (Cardiology Explained): The Electrocardiogram'
			},
			{
				t: 'How many precordial (chest) leads are in a 12-lead ECG?',
				d: 'Six, labeled V1 through V6',
				c: 0,
				w: [
					'Three, labeled V1 through V3',
					'Four, labeled V1 through V4',
					'Ten, labeled V1 through V10'
				],
				qd: 'Six, labeled V1 through V6',
				qw: [
					'Three, labeled V1 through V3',
					'Four, labeled V1 through V4',
					'Ten, labeled V1 through V10'
				],
				e: 'The six precordial leads, V1 to V6, sit across the chest. Together with the six limb leads they give 12 views of the heart.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Which augmented lead uses the left leg as its positive electrode?',
				d: 'aVF',
				c: 0,
				w: ['aVR', 'aVL', 'V6'],
				qd: 'aVF',
				qw: ['aVR', 'aVL', 'V6'],
				e: 'Cardiology Explained pairs aVR with the right arm, aVL with the left arm, and aVF with the left leg. The F stands for foot, which points toward the inferior wall.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2214/',
				s: 'NCBI Bookshelf (Cardiology Explained): The Electrocardiogram'
			},
			{
				t: 'What does each ECG lead show?',
				d: 'The electrical activity from one angle',
				c: 0,
				w: [
					"The heart's pumping strength in one chamber",
					'The blood flow through one coronary artery',
					'The oxygen level in one region of the heart'
				],
				qd: 'The electrical activity from one angle',
				qw: [
					"The heart's pumping strength in one chamber",
					'The blood flow through one coronary artery',
					'The oxygen level in one region of the heart'
				],
				e: 'MedlinePlus explains that an ECG records the electrical activity of the heart. Each lead is a different view of that same activity, so 12 leads give 12 angles.',
				u: 'https://medlineplus.gov/ency/article/003868.htm',
				s: 'MedlinePlus: Electrocardiogram'
			},
			{
				t: 'Under the AHA color code used in the United States, which color is the right arm electrode?',
				d: 'White',
				c: 1,
				w: ['Black', 'Red', 'Green'],
				qd: 'White',
				qw: ['Black', 'Red', 'Green'],
				e: 'Open RN lists white for the right arm, black for the left arm, red for the left leg, and green for the right leg. A common memory aid is white on the right.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'What color is the LA lead wire on a U.S. (AHA) cable?',
				d: 'Black',
				c: 1,
				w: ['White', 'Red', 'Brown'],
				qd: 'Black',
				qw: ['White', 'Red', 'Brown'],
				e: "The left arm lead is black and the left leg lead is red, which gives the memory aid smoke over fire. Both sit on the patient's left side.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'On the AHA color code, which lead wire is red?',
				d: 'Left leg (LL)',
				c: 1,
				w: ['Right leg (RL)', 'Left arm (LA)', 'Right arm (RA)'],
				qd: 'Left leg (LL)',
				qw: ['Right leg (RL)', 'Left arm (LA)', 'Right arm (RA)'],
				e: 'In the U.S. color code the left leg electrode is red and the right leg electrode is green. Remember smoke (black) over fire (red) on the left side.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'Which limb electrode is green on a U.S. lead set?',
				d: 'Right leg (RL)',
				c: 1,
				w: ['Left leg (LL)', 'Right arm (RA)', 'Left arm (LA)'],
				qd: 'Right leg (RL)',
				qw: ['Left leg (LL)', 'Right arm (RA)', 'Left arm (LA)'],
				e: 'The right leg electrode is green in the AHA code. Clouds (white) over grass (green) helps you remember the two electrodes on the right side.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'What happens on the ECG when the right and left arm electrodes are reversed?',
				d: 'Lead I turns upside down, with negative P, QRS, and T',
				c: 1,
				w: [
					'Lead II becomes a flat line with no visible waveforms at all',
					'All chest leads show the same tall R wave',
					'The rhythm strip shows a false fast heart rate'
				],
				qd: 'Lead I turns upside down, with negative P, QRS, and T',
				qw: [
					'Lead II becomes a flat line with no visible waveforms at all',
					'All chest leads show the same tall R wave',
					'The rhythm strip shows a false fast heart rate'
				],
				e: 'Swapping the arm electrodes inverts lead I in sinus rhythm so P, QRS, and T are negative, and aVR swaps with aVL. Check the arm electrodes when lead I is unexpectedly negative.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6932211/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Technical Mistakes during the Acquisition of the ECG'
			},
			{
				t: 'Where is the V1 electrode placed?',
				d: 'Fourth intercostal space, right sternal border',
				c: 2,
				w: [
					'Fourth intercostal space, left sternal border',
					'Fifth intercostal space, midclavicular line',
					'Fifth intercostal space, left midaxillary line'
				],
				qd: 'Fourth intercostal space, right sternal border',
				qw: [
					'Fourth intercostal space, left sternal border',
					'Fifth intercostal space, midclavicular line',
					'Fifth intercostal space, left midaxillary line'
				],
				e: 'V1 goes in the fourth intercostal space just right of the sternum, and V2 mirrors it on the left. Placing V1 and V2 too high is the most common chest lead error.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10902517/',
				s: 'PubMed Central (Cureus): ECG Changes Simulated by Improper Electrode Placement'
			},
			{
				t: 'Where is the V2 electrode placed?',
				d: 'Fourth intercostal space, left sternal border',
				c: 2,
				w: [
					'Fourth intercostal space, right sternal border',
					'Third intercostal space, left sternal border',
					'Fifth intercostal space, left sternal border'
				],
				qd: 'Fourth intercostal space, left sternal border',
				qw: [
					'Fourth intercostal space, right sternal border',
					'Third intercostal space, left sternal border',
					'Fifth intercostal space, left sternal border'
				],
				e: 'V2 sits in the fourth intercostal space at the left edge of the sternum. Upward displacement of V1 and V2 is a frequent placement error.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10902517/',
				s: 'PubMed Central (Cureus): ECG Changes Simulated by Improper Electrode Placement'
			},
			{
				t: 'Where is the V4 electrode placed?',
				d: 'Fifth intercostal space, midclavicular line',
				c: 2,
				w: [
					'Fourth intercostal space, midclavicular line',
					'Fifth intercostal space, anterior axillary line',
					'Sixth intercostal space, midaxillary line'
				],
				qd: 'Fifth intercostal space, midclavicular line',
				qw: [
					'Fourth intercostal space, midclavicular line',
					'Fifth intercostal space, anterior axillary line',
					'Sixth intercostal space, midaxillary line'
				],
				e: 'StatPearls places V4 in the fifth intercostal space at the midclavicular line. Placing V4 before V3 makes it easier to put V3 midway between V2 and V4.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Where should the V3 electrode go?',
				d: 'Midway between V2 and V4',
				c: 2,
				w: [
					'Midway between V1 and V2',
					'Midway between V4 and V6',
					'Directly over the lower sternum'
				],
				qd: 'Midway between V2 and V4',
				qw: [
					'Midway between V1 and V2',
					'Midway between V4 and V6',
					'Directly over the lower sternum'
				],
				e: 'V3 does not have a rib space of its own; it sits halfway between V2 and V4. That is why V4 is usually placed before V3.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'At what landmark is the V6 electrode placed?',
				d: 'Left midaxillary line, level with V4',
				c: 2,
				w: [
					'Left anterior axillary line, level with V4',
					'Left midclavicular line, level with V4',
					'Left posterior axillary line, one space higher'
				],
				qd: 'Left midaxillary line, level with V4',
				qw: [
					'Left anterior axillary line, level with V4',
					'Left midclavicular line, level with V4',
					'Left posterior axillary line, one space higher'
				],
				e: 'V6 sits at the left midaxillary line on the same horizontal level as V4, in the fifth intercostal space. V5 lies between V4 and V6.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Which chest electrode sits at the left anterior axillary line?',
				d: 'V5',
				c: 2,
				w: ['V4', 'V6', 'V3'],
				qd: 'V5',
				qw: ['V4', 'V6', 'V3'],
				e: 'V5 goes at the left anterior axillary line, between V4 and V6. Cardiology Explained stresses running V5 and V6 horizontally from V4 rather than up toward the axilla.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK2214/',
				s: 'NCBI Bookshelf (Cardiology Explained): The Electrocardiogram'
			},
			{
				t: 'Which common error places V1 and V2 too high on the chest?',
				d: 'Putting them in the second or third intercostal space',
				c: 2,
				w: [
					'Putting them along the left midclavicular line instead',
					'Putting them on the left midaxillary line',
					'Putting them below the xiphoid process'
				],
				qd: 'Putting them in the second or third intercostal space',
				qw: [
					'Putting them along the left midclavicular line instead',
					'Putting them on the left midaxillary line',
					'Putting them below the xiphoid process'
				],
				e: 'Placing V1 and V2 above the fourth intercostal space is the most frequent chest lead misplacement. It can change the shape of the waves and lead to a wrong reading.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10902517/',
				s: 'PubMed Central (Cureus): ECG Changes Simulated by Improper Electrode Placement'
			},
			{
				t: 'Which leads look at the inferior wall of the heart?',
				d: 'II, III, and aVF',
				c: 3,
				w: ['I, aVL, V5, and V6', 'V1 and V2', 'V3 and V4'],
				qd: 'II, III, and aVF',
				qw: ['I, aVL, V5, and V6', 'V1 and V2', 'V3 and V4'],
				e: 'StatPearls describes inferior MI as ST elevation in the inferior leads II, III, and aVF. The right coronary artery usually supplies this wall.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470572/',
				s: 'NCBI Bookshelf (StatPearls): Inferior Myocardial Infarction'
			},
			{
				t: 'Which leads view the lateral wall?',
				d: 'I, aVL, V5, and V6',
				c: 3,
				w: ['II, III, aVF, and aVR', 'V1 and V2', 'aVR and V1'],
				qd: 'I, aVL, V5, and V6',
				qw: ['II, III, aVF, and aVR', 'V1 and V2', 'aVR and V1'],
				e: 'StatPearls describes lateral wall infarction as ST elevation in leads I, aVL, V5, and V6. Branches of the circumflex and left anterior descending arteries supply this wall.',
				u: 'https://pubmed.ncbi.nlm.nih.gov/30725913/',
				s: 'PubMed (StatPearls): Lateral Wall Myocardial Infarction'
			},
			{
				t: 'Which chest leads sit closest to the septum and define the classic anteroseptal pattern?',
				d: 'V1 and V2',
				c: 3,
				w: ['V5 and V6', 'II and III', 'I and aVL'],
				qd: 'V1 and V2',
				qw: ['V5 and V6', 'II and III', 'I and aVL'],
				e: 'StatPearls notes that Q waves or ST changes in V1 and V2 define the classic anteroseptal presentation, sometimes extending to V3 or V4. These leads lie over the front of the septum.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK540996/',
				s: 'NCBI Bookshelf (StatPearls): Anteroseptal Myocardial Infarction'
			},
			{
				t: 'Which leads face the front of the heart and join V1 and V2 in the V1 to V4 group?',
				d: 'V3 and V4',
				c: 3,
				w: ['V5 and V6', 'aVR and aVL', 'II and III'],
				qd: 'V3 and V4',
				qw: ['V5 and V6', 'aVR and aVL', 'II and III'],
				e: 'Anteroseptal changes can extend from V1 and V2 into V3 and V4, which lie over the anterior wall. A simple memory aid is anterior means front.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK540996/',
				s: 'NCBI Bookshelf (StatPearls): Anteroseptal Myocardial Infarction'
			},
			{
				t: 'Which coronary artery usually supplies the inferior wall?',
				d: 'The right coronary artery',
				c: 3,
				w: [
					'The left anterior descending artery',
					'The circumflex artery',
					'The left main coronary artery'
				],
				qd: 'The right coronary artery',
				qw: [
					'The left anterior descending artery',
					'The circumflex artery',
					'The left main coronary artery'
				],
				e: 'StatPearls lists the right coronary artery as the usual supply to the inferior and posterior walls. The left anterior descending artery supplies the anteroseptal region.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Which coronary artery supplies the anteroseptal region?',
				d: 'The left anterior descending artery',
				c: 3,
				w: [
					'The right coronary artery and its marginal branch',
					'The circumflex artery',
					'The posterior descending artery'
				],
				qd: 'The left anterior descending artery',
				qw: [
					'The right coronary artery and its marginal branch',
					'The circumflex artery',
					'The posterior descending artery'
				],
				e: 'According to StatPearls, the left anterior descending artery supplies the anteroseptal wall and its distal part supplies the anteroapical area. The circumflex artery supplies the anterolateral region.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Which artery usually supplies the lateral wall seen in I, aVL, V5, and V6?',
				d: 'The circumflex artery',
				c: 3,
				w: [
					'The right coronary artery',
					'The left anterior descending artery',
					'The posterior descending artery'
				],
				qd: 'The circumflex artery',
				qw: [
					'The right coronary artery',
					'The left anterior descending artery',
					'The posterior descending artery'
				],
				e: 'StatPearls lists the circumflex artery as the usual supply for the anterolateral region. Lateral lead changes therefore often point to a blocked circumflex branch.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'In a 5-lead telemetry setup, where does the brown chest electrode usually go?',
				d: 'Fourth intercostal space, right sternal border (V1)',
				c: 4,
				w: [
					'Fifth intercostal space, left midaxillary line (V6)',
					'Below the left clavicle near the shoulder',
					'Left upper quadrant of the abdomen'
				],
				qd: 'Fourth intercostal space, right sternal border (V1)',
				qw: [
					'Fifth intercostal space, left midaxillary line (V6)',
					'Below the left clavicle near the shoulder',
					'Left upper quadrant of the abdomen'
				],
				e: 'Open RN places the brown chest electrode at V1, the fourth intercostal space on the right sternal border. The other four electrodes sit near the shoulders and on the upper abdomen.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'In 5-lead telemetry, where is the white RA electrode placed?',
				d: 'Below the right clavicle near the shoulder',
				c: 4,
				w: [
					'Below the left clavicle near the shoulder',
					'On the right upper quadrant of the abdomen',
					'On the left upper quadrant of the abdomen'
				],
				qd: 'Below the right clavicle near the shoulder',
				qw: [
					'Below the left clavicle near the shoulder',
					'On the right upper quadrant of the abdomen',
					'On the left upper quadrant of the abdomen'
				],
				e: 'Open RN places white RA in the right infraclavicular fossa near the shoulder and black LA in the same spot on the left. Red LL and green RL go below the rib cage on the upper abdomen.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'In 5-lead telemetry, where is the red LL electrode placed?',
				d: 'Below the rib cage on the left upper abdomen',
				c: 4,
				w: [
					'Below the rib cage on the right upper abdomen',
					'Below the left clavicle near the shoulder',
					'Fifth intercostal space, left midaxillary line'
				],
				qd: 'Below the rib cage on the left upper abdomen',
				qw: [
					'Below the rib cage on the right upper abdomen',
					'Below the left clavicle near the shoulder',
					'Fifth intercostal space, left midaxillary line'
				],
				e: "Red LL goes below the rib cage on the left upper quadrant of the abdomen in Open RN's telemetry checklist. Green RL takes the same position on the right.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			}
		]
	},
	{
		slug: 'ekg-paper-intervals-study',
		cert: 'ekg',
		title: 'ECG Paper, Intervals & Heart Rate Study Guide (Handout)',
		label: 'EKG: Paper, Intervals & Heart Rate (Handout)',
		lede: 'Grid timing, normal intervals, three heart rate methods, and the step-by-step strip read.',
		categories: [
			'ECG paper and calibration',
			'Waves and normal intervals',
			'Heart rate methods',
			'Systematic strip reading'
		],
		cards: [
			{
				t: 'At what speed does standard ECG paper run?',
				d: '25 mm per second',
				c: 0,
				w: ['50 mm per second', '10 mm per second', '100 mm per second'],
				qd: '25 mm per second',
				qw: ['50 mm per second', '10 mm per second', '100 mm per second'],
				e: 'StatPearls lists a standard paper speed of 25 mm per second. At that speed each small box equals 0.04 seconds and each large box equals 0.20 seconds.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'How much time does one small box represent at standard paper speed?',
				d: '0.04 seconds',
				c: 0,
				w: ['0.20 seconds', '0.08 seconds', '0.40 seconds'],
				qd: '0.04 seconds',
				qw: ['0.20 seconds', '0.08 seconds', '0.40 seconds'],
				e: 'One small box is 1 mm wide and equals 0.04 seconds at 25 mm per second. Five small boxes make one large box of 0.20 seconds.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'At standard speed, what length of time fits inside one large box?',
				d: '0.20 seconds',
				c: 0,
				w: ['0.04 seconds', '0.50 seconds', '1.00 second'],
				qd: '0.20 seconds',
				qw: ['0.04 seconds', '0.50 seconds', '1.00 second'],
				e: 'A large box contains five small boxes of 0.04 seconds each, for a total of 0.20 seconds. Five large boxes equal one second of recording.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'How many large boxes make up one second on standard ECG paper?',
				d: 'Five large boxes',
				c: 0,
				w: ['Three large boxes', 'Ten large boxes', 'Twenty-five large boxes'],
				qd: 'Five large boxes',
				qw: ['Three large boxes', 'Ten large boxes', 'Twenty-five large boxes'],
				e: 'Each large box equals 0.20 seconds, so five large boxes equal one second. That means 30 large boxes make a six second strip.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What does the vertical axis of ECG paper measure?',
				d: 'Voltage, or the size of the electrical signal',
				c: 0,
				w: [
					'Time, in fractions of a second',
					'Heart rate in beats per minute',
					'Blood pressure, in millimeters of mercury (mmHg)'
				],
				qd: 'Voltage, or the size of the electrical signal',
				qw: [
					'Time, in fractions of a second',
					'Heart rate in beats per minute',
					'Blood pressure, in millimeters of mercury (mmHg)'
				],
				e: 'Time runs along the horizontal axis and voltage runs along the vertical axis. With standard calibration, 10 mm of height equals 1 mV.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What is the standard calibration for ECG amplitude?',
				d: '10 mm equals 1 mV',
				c: 0,
				w: ['5 mm equals 1 mV', '20 mm equals 1 mV', '1 mm equals 1 mV'],
				qd: '10 mm equals 1 mV',
				qw: ['5 mm equals 1 mV', '20 mm equals 1 mV', '1 mm equals 1 mV'],
				e: 'StatPearls lists standard calibration as 10 mm per mV. Checking the calibration mark helps you tell real voltage changes from a machine setting change.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'How many seconds of recording does a strip of 30 large boxes show?',
				d: 'Six seconds',
				c: 0,
				w: ['Three seconds', 'Ten seconds', 'Thirty seconds'],
				qd: 'Six seconds',
				qw: ['Three seconds', 'Ten seconds', 'Thirty seconds'],
				e: 'Each large box is 0.20 seconds, so 30 large boxes equal six seconds. A six second strip is used for the count and multiply by 10 heart rate method.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What does the horizontal axis of ECG paper measure?',
				d: 'Time, read from left to right',
				c: 0,
				w: [
					'Voltage, read from bottom to top',
					'Heart rate in beats per minute',
					'Oxygen level in the blood'
				],
				qd: 'Time, read from left to right',
				qw: [
					'Voltage, read from bottom to top',
					'Heart rate in beats per minute',
					'Oxygen level in the blood'
				],
				e: 'Time runs along the horizontal axis of ECG paper, so the width of a wave or interval shows how long it lasts. The vertical axis shows voltage.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What is the normal range for the PR interval?',
				d: '0.12 to 0.20 seconds',
				c: 1,
				w: ['0.06 to 0.10 seconds', '0.36 to 0.44 seconds', '0.20 to 0.30 seconds'],
				qd: '0.12 to 0.20 seconds',
				qw: ['0.06 to 0.10 seconds', '0.36 to 0.44 seconds', '0.20 to 0.30 seconds'],
				e: 'StatPearls lists a normal PR interval of 120 to 200 milliseconds, or 3 to 5 small boxes. A PR longer than 0.20 seconds suggests first degree AV block.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK448164/',
				s: 'NCBI Bookshelf (StatPearls): First-Degree Atrioventricular Block'
			},
			{
				t: 'What is the upper limit of a normal, narrow QRS duration?',
				d: 'Less than 0.12 seconds',
				c: 1,
				w: ['Less than 0.20 seconds', 'Less than 0.04 seconds', 'Less than 0.44 seconds'],
				qd: 'Less than 0.12 seconds',
				qw: ['Less than 0.20 seconds', 'Less than 0.04 seconds', 'Less than 0.44 seconds'],
				e: 'A normal QRS lasts about 60 to 100 milliseconds, and a QRS under 120 milliseconds is considered narrow. A wider QRS suggests a ventricular origin or a bundle branch delay.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What is the approximate normal range for the QT interval?',
				d: '0.36 to 0.44 seconds',
				c: 1,
				w: ['0.12 to 0.20 seconds', '0.06 to 0.10 seconds', '0.50 to 0.60 seconds'],
				qd: '0.36 to 0.44 seconds',
				qw: ['0.12 to 0.20 seconds', '0.06 to 0.10 seconds', '0.50 to 0.60 seconds'],
				e: 'StatPearls describes a normal QT of roughly 360 to 440 milliseconds, adjusted for heart rate. A prolonged QT increases the risk of torsades de pointes.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK534864/',
				s: 'NCBI Bookshelf (StatPearls): Physiology, QT Interval'
			},
			{
				t: 'Where does the QT interval begin and end?',
				d: 'From the start of the QRS to the end of the T wave',
				c: 1,
				w: [
					'From the start of the P wave to the start of the QRS',
					'From the end of the QRS to the start of the T wave',
					'From the peak of one R wave to the next R wave'
				],
				qd: 'From the start of the QRS to the end of the T wave',
				qw: [
					'From the start of the P wave to the start of the QRS',
					'From the end of the QRS to the start of the T wave',
					'From the peak of one R wave to the next R wave'
				],
				e: 'The QT interval covers ventricular depolarization and repolarization, from the start of the QRS complex to the end of the T wave. It shortens as heart rate rises.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK534864/',
				s: 'NCBI Bookshelf (StatPearls): Physiology, QT Interval'
			},
			{
				t: 'Why is a prolonged QT interval a concern?',
				d: 'It raises the risk of a dangerous ventricular arrhythmia',
				c: 1,
				w: [
					'It means the SA node has stopped firing on its own schedule',
					'It shows the electrodes have come loose from the skin',
					"It means the patient's blood pressure is low"
				],
				qd: 'It raises the risk of a dangerous ventricular arrhythmia',
				qw: [
					'It means the SA node has stopped firing on its own schedule',
					'It shows the electrodes have come loose from the skin',
					"It means the patient's blood pressure is low"
				],
				e: 'Long QT syndrome makes the heart vulnerable to torsades de pointes, a polymorphic ventricular tachycardia. This can lead to fainting or sudden cardiac death.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK441860/',
				s: 'NCBI Bookshelf (StatPearls): Long QT Syndrome'
			},
			{
				t: 'How many small boxes make up a normal PR interval?',
				d: 'Three to five small boxes',
				c: 1,
				w: [
					'One to two small boxes',
					'Six to eight small boxes',
					'Nine to eleven small boxes'
				],
				qd: 'Three to five small boxes',
				qw: [
					'One to two small boxes',
					'Six to eight small boxes',
					'Nine to eleven small boxes'
				],
				e: 'Each small box is 0.04 seconds, so 3 to 5 small boxes equal 0.12 to 0.20 seconds. That is the normal PR interval range.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK448164/',
				s: 'NCBI Bookshelf (StatPearls): First-Degree Atrioventricular Block'
			},
			{
				t: 'Which part of the tracing runs from the end of the QRS complex to the start of the T wave?',
				d: 'The ST segment',
				c: 1,
				w: ['The PR interval', 'The QT interval', 'The R to R interval'],
				qd: 'The ST segment',
				qw: ['The PR interval', 'The QT interval', 'The R to R interval'],
				e: 'The ST segment begins at the J point at the end of the QRS and ends at the start of the T wave. It is normally flat at the baseline.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What finding on an ECG suggests ischemia when it appears in related leads?',
				d: 'ST depression greater than 1 mm',
				c: 1,
				w: [
					'A PR interval of about 0.16 seconds',
					'A narrow QRS of 0.08 seconds',
					'An upright P wave in lead II'
				],
				qd: 'ST depression greater than 1 mm',
				qw: [
					'A PR interval of about 0.16 seconds',
					'A narrow QRS of 0.08 seconds',
					'An upright P wave in lead II'
				],
				e: 'StatPearls notes that ST depression greater than 1 mm suggests myocardial ischemia. Report ST changes right away rather than waiting for the full read.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'How much ST elevation in a chest lead is considered significant?',
				d: 'At least 2 mm',
				c: 1,
				w: ['At least 0.5 mm', 'At least 5 mm', 'At least 10 mm'],
				qd: 'At least 2 mm',
				qw: ['At least 0.5 mm', 'At least 5 mm', 'At least 10 mm'],
				e: 'StatPearls lists significant ST elevation as at least 1 mm in a limb lead or at least 2 mm in a precordial lead. These changes can signal an acute heart attack.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'How is heart rate found with the 300 method?',
				d: 'Divide 300 by the number of large boxes between two R waves',
				c: 2,
				w: [
					'Divide 300 by the number of small boxes between two R waves',
					'Multiply the number of R waves in a strip by 300',
					'Subtract the number of large boxes from 300'
				],
				qd: 'Divide 300 by the number of large boxes between two R waves',
				qw: [
					'Divide 300 by the number of small boxes between two R waves',
					'Multiply the number of R waves in a strip by 300',
					'Subtract the number of large boxes from 300'
				],
				e: 'There are 300 large boxes in one minute of tracing, so 300 divided by the large boxes between R waves gives the rate. This works best for regular rhythms.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'How is heart rate found with the 1500 method?',
				d: 'Divide 1500 by the number of small boxes between two R waves',
				c: 2,
				w: [
					'Divide 1500 by the number of large boxes between two R waves',
					'Multiply the number of P waves in a strip by 1500',
					'Divide 1500 by the number of QRS complexes in a strip'
				],
				qd: 'Divide 1500 by the number of small boxes between two R waves',
				qw: [
					'Divide 1500 by the number of large boxes between two R waves',
					'Multiply the number of P waves in a strip by 1500',
					'Divide 1500 by the number of QRS complexes in a strip'
				],
				e: 'One minute of tracing holds 1500 small boxes, so dividing 1500 by the small boxes between R waves gives a precise rate. It is used for regular rhythms.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'Which heart rate method works best for an irregular rhythm?',
				d: 'Count QRS complexes in six seconds and multiply by 10',
				c: 2,
				w: [
					'Divide 300 by the number of large boxes between two R waves',
					'Divide 1500 by the small boxes between two R waves',
					'Count P waves in one large box and multiply by 300'
				],
				qd: 'Count QRS complexes in six seconds and multiply by 10',
				qw: [
					'Divide 300 by the number of large boxes between two R waves',
					'Divide 1500 by the small boxes between two R waves',
					'Count P waves in one large box and multiply by 300'
				],
				e: 'The six second method averages the rate over several beats, so it handles irregular rhythms. The box methods assume a regular R to R distance.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What is the heart rate when there are four large boxes between R waves?',
				d: '75 beats per minute',
				c: 2,
				w: ['60 beats per minute', '100 beats per minute', '50 beats per minute'],
				qd: '75 beats per minute',
				qw: ['60 beats per minute', '100 beats per minute', '50 beats per minute'],
				e: 'Using the 300 method, 300 divided by 4 large boxes gives 75 beats per minute. That rate falls inside the normal sinus range of 60 to 100.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What heart rate is shown by 20 small boxes between R waves?',
				d: '75 beats per minute',
				c: 2,
				w: ['150 beats per minute', '50 beats per minute', '30 beats per minute'],
				qd: '75 beats per minute',
				qw: ['150 beats per minute', '50 beats per minute', '30 beats per minute'],
				e: 'With the 1500 method, 1500 divided by 20 small boxes equals 75 beats per minute. Twenty small boxes is the same as four large boxes.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What is the heart rate if a six second strip shows 8 QRS complexes?',
				d: '80 beats per minute',
				c: 2,
				w: ['48 beats per minute', '60 beats per minute', '100 beats per minute'],
				qd: '80 beats per minute',
				qw: ['48 beats per minute', '60 beats per minute', '100 beats per minute'],
				e: 'Multiply the QRS count in six seconds by 10 to estimate the rate per minute. Eight complexes times 10 gives 80 beats per minute.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'What heart rate is shown by two large boxes between R waves?',
				d: '150 beats per minute',
				c: 2,
				w: ['75 beats per minute', '100 beats per minute', '300 beats per minute'],
				qd: '150 beats per minute',
				qw: ['75 beats per minute', '100 beats per minute', '300 beats per minute'],
				e: 'Using the 300 method, 300 divided by 2 large boxes gives 150 beats per minute. A rate above 100 is called tachycardia.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'If R waves are five large boxes apart, what is the heart rate?',
				d: '60 beats per minute',
				c: 2,
				w: ['50 beats per minute', '75 beats per minute', '150 beats per minute'],
				qd: '60 beats per minute',
				qw: ['50 beats per minute', '75 beats per minute', '150 beats per minute'],
				e: 'Using the 300 method, 300 divided by 5 large boxes gives 60 beats per minute. That is the lower edge of the normal sinus range.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK549803/',
				s: 'NCBI Bookshelf (StatPearls): Electrocardiogram'
			},
			{
				t: 'When reading a strip, which step usually comes first?',
				d: 'Determining the heart rate',
				c: 3,
				w: [
					'Measuring the QT interval first',
					'Naming the rhythm',
					'Checking the ST segment'
				],
				qd: 'Determining the heart rate',
				qw: [
					'Measuring the QT interval first',
					'Naming the rhythm',
					'Checking the ST segment'
				],
				e: 'A systematic read starts with the rate, then rhythm, P waves, PR interval, and QRS. Naming the rhythm comes last, after all measurements are done.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'How do you check whether a rhythm is regular?',
				d: 'Compare the distances between consecutive R waves',
				c: 3,
				w: [
					'Compare the height of each T wave',
					'Count how many P waves fall inside one single large box',
					'Measure the width of one QRS complex'
				],
				qd: 'Compare the distances between consecutive R waves',
				qw: [
					'Compare the height of each T wave',
					'Count how many P waves fall inside one single large box',
					'Measure the width of one QRS complex'
				],
				e: 'A regular rhythm has equal R to R intervals. Calipers or a marked paper edge help compare each R to R distance across the strip.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK594492/',
				s: 'NCBI Bookshelf (Open RN Nursing Advanced Skills): Chapter 7, Interpret Basic ECG'
			},
			{
				t: 'What should you look for when checking P waves on a strip?',
				d: 'A P wave before every QRS and a QRS after every P wave',
				c: 3,
				w: [
					'A P wave that is taller than the QRS complex beside it',
					'A P wave that appears after each T wave',
					'A P wave that changes shape in every beat'
				],
				qd: 'A P wave before every QRS and a QRS after every P wave',
				qw: [
					'A P wave that is taller than the QRS complex beside it',
					'A P wave that appears after each T wave',
					'A P wave that changes shape in every beat'
				],
				e: 'In normal sinus rhythm, each QRS is preceded by an upright, matching P wave. Missing, extra, or odd P waves point to an atrial or junctional rhythm or an AV block.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK537011/',
				s: 'NCBI Bookshelf (StatPearls): Sinus Arrhythmia'
			},
			{
				t: 'What are the criteria for normal sinus rhythm?',
				d: 'Regular rhythm, rate 60 to 100, P before each QRS, normal PR',
				c: 3,
				w: [
					'Irregular rhythm, rate 40 to 60, inverted P waves, and short PR',
					'Regular rhythm, rate 100 to 150, no P waves, wide QRS',
					'Irregular rhythm, rate 60 to 100, wavy baseline, no PR'
				],
				qd: 'Regular rhythm, rate 60 to 100, P before each QRS, normal PR',
				qw: [
					'Irregular rhythm, rate 40 to 60, inverted P waves, and short PR',
					'Regular rhythm, rate 100 to 150, no P waves, wide QRS',
					'Irregular rhythm, rate 60 to 100, wavy baseline, no PR'
				],
				e: 'Normal sinus rhythm comes from the SA node at 60 to 100 beats per minute with a P wave before each QRS and a normal PR interval. Rhythms outside these criteria need further review.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK537011/',
				s: 'NCBI Bookshelf (StatPearls): Sinus Arrhythmia'
			},
			{
				t: "What should you do first if you see new ST elevation on a patient's ECG?",
				d: 'Report it to the nurse or provider right away',
				c: 3,
				w: [
					'Finish the full interpretation before telling anyone',
					'Repeat the ECG tomorrow to see if it persists',
					'Remove the electrodes and reapply them in new spots'
				],
				qd: 'Report it to the nurse or provider right away',
				qw: [
					'Finish the full interpretation before telling anyone',
					'Repeat the ECG tomorrow to see if it persists',
					'Remove the electrodes and reapply them in new spots'
				],
				e: "ST elevation in related leads can mean an acute heart attack, which is time sensitive. Report it at once and follow the facility's protocol.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470572/',
				s: 'NCBI Bookshelf (StatPearls): Inferior Myocardial Infarction'
			}
		]
	},
	{
		slug: 'ekg-rhythm-recognition-study',
		cert: 'ekg',
		title: 'Rhythm Strip Recognition Study Guide (Handout)',
		label: 'EKG: Rhythm Strip Recognition (Handout)',
		lede: 'Sinus, atrial, junctional, and ventricular rhythms, heart blocks, and which strips need help now.',
		categories: [
			'Sinus rhythms',
			'Atrial rhythms',
			'Junctional rhythms',
			'Ventricular rhythms',
			'AV heart blocks'
		],
		cards: [
			{
				t: 'What heart rate defines sinus bradycardia?',
				d: 'Below 60 beats per minute',
				c: 0,
				w: [
					'Below 40 beats per minute',
					'Above 100 beats per minute',
					'Between 60 and 100 beats per minute'
				],
				qd: 'Below 60 beats per minute',
				qw: [
					'Below 40 beats per minute',
					'Above 100 beats per minute',
					'Between 60 and 100 beats per minute'
				],
				e: 'Sinus bradycardia is a sinus rhythm with a rate under 60 beats per minute. It can be normal in athletes and during sleep, but it can cause symptoms in others.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK493201/',
				s: 'NCBI Bookshelf (StatPearls): Sinus Bradycardia'
			},
			{
				t: 'What heart rate defines sinus tachycardia?',
				d: 'Above 100 beats per minute',
				c: 0,
				w: [
					'Above 150 beats per minute',
					'Below 60 beats per minute',
					'Between 40 and 60 beats per minute'
				],
				qd: 'Above 100 beats per minute',
				qw: [
					'Above 150 beats per minute',
					'Below 60 beats per minute',
					'Between 40 and 60 beats per minute'
				],
				e: 'Sinus tachycardia is a sinus rhythm faster than 100 beats per minute. Fever, pain, anxiety, exercise, and blood loss are common causes.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK558923/',
				s: 'NCBI Bookshelf (StatPearls): Arrhythmias'
			},
			{
				t: 'What feature defines sinus arrhythmia?',
				d: 'The rate changes with breathing in and out',
				c: 0,
				w: [
					'The P waves are missing before each QRS',
					'The QRS complexes are wide and bizarre',
					'The PR interval lengthens until a beat drops'
				],
				qd: 'The rate changes with breathing in and out',
				qw: [
					'The P waves are missing before each QRS',
					'The QRS complexes are wide and bizarre',
					'The PR interval lengthens until a beat drops'
				],
				e: 'In sinus arrhythmia, the heart rate rises with inspiration and falls with expiration. StatPearls notes it is common in healthy young people and usually harmless.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK537011/',
				s: 'NCBI Bookshelf (StatPearls): Sinus Arrhythmia'
			},
			{
				t: 'Why can sinus bradycardia be normal in a trained athlete?',
				d: 'A conditioned heart pumps more blood per beat',
				c: 0,
				w: [
					'The SA node stops firing whenever the body is at rest',
					'Athletes have extra conduction pathways',
					'The ventricles take over pacing at rest'
				],
				qd: 'A conditioned heart pumps more blood per beat',
				qw: [
					'The SA node stops firing whenever the body is at rest',
					'Athletes have extra conduction pathways',
					'The ventricles take over pacing at rest'
				],
				e: 'Trained athletes often have resting rates under 60 because their hearts pump more blood with each beat. StatPearls lists athletic conditioning and sleep as normal causes of sinus bradycardia.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK493201/',
				s: 'NCBI Bookshelf (StatPearls): Sinus Bradycardia'
			},
			{
				t: 'In a sinus rhythm, what is seen before every QRS complex?',
				d: 'An upright P wave with a normal PR interval',
				c: 0,
				w: [
					'A sawtooth flutter wave',
					'A wavy, uneven baseline with no P waves at all',
					'An inverted P wave after the QRS'
				],
				qd: 'An upright P wave with a normal PR interval',
				qw: [
					'A sawtooth flutter wave',
					'A wavy, uneven baseline with no P waves at all',
					'An inverted P wave after the QRS'
				],
				e: 'Sinus rhythms start in the SA node, so each QRS is preceded by an upright P wave in lead II and a normal PR interval. Missing or inverted P waves suggest another origin.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK537011/',
				s: 'NCBI Bookshelf (StatPearls): Sinus Arrhythmia'
			},
			{
				t: 'Which rhythm shows no clear P waves and irregularly irregular R to R intervals?',
				d: 'Atrial fibrillation',
				c: 1,
				w: ['Atrial flutter', 'Sinus arrhythmia', 'First degree AV block'],
				qd: 'Atrial fibrillation',
				qw: ['Atrial flutter', 'Sinus arrhythmia', 'First degree AV block'],
				e: 'StatPearls describes atrial fibrillation as an irregularly irregular rhythm without distinct P waves. The baseline may look wavy from chaotic atrial activity.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK526072/',
				s: 'NCBI Bookshelf (StatPearls): Atrial Fibrillation'
			},
			{
				t: 'Which rhythm shows a sawtooth pattern of flutter waves?',
				d: 'Atrial flutter',
				c: 1,
				w: ['Atrial fibrillation', 'Ventricular fibrillation', 'Junctional rhythm'],
				qd: 'Atrial flutter',
				qw: ['Atrial fibrillation', 'Ventricular fibrillation', 'Junctional rhythm'],
				e: 'Atrial flutter produces regular sawtooth flutter waves, best seen in leads II, III, and aVF. The atrial rate is often close to 300 per minute.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK540985/',
				s: 'NCBI Bookshelf (StatPearls): Atrial Flutter'
			},
			{
				t: 'What is the typical atrial rate in atrial flutter?',
				d: 'About 300 per minute',
				c: 1,
				w: ['About 60 per minute', 'About 100 per minute', 'About 600 per minute'],
				qd: 'About 300 per minute',
				qw: ['About 60 per minute', 'About 100 per minute', 'About 600 per minute'],
				e: 'In typical atrial flutter the atria fire at roughly 300 per minute. The AV node usually lets only some of these through, often in a 2 to 1 pattern.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK540985/',
				s: 'NCBI Bookshelf (StatPearls): Atrial Flutter'
			},
			{
				t: 'Why does atrial fibrillation raise the risk of stroke?',
				d: 'Blood can pool in the atria and form clots',
				c: 1,
				w: [
					'The heart rate drops too low to reach the brain',
					'The ventricles stop pumping between beats',
					'The SA node sends signals to the brain'
				],
				qd: 'Blood can pool in the atria and form clots',
				qw: [
					'The heart rate drops too low to reach the brain',
					'The ventricles stop pumping between beats',
					'The SA node sends signals to the brain'
				],
				e: 'In atrial fibrillation the atria quiver instead of contracting, so blood can pool and clot. A clot that travels to the brain can cause a stroke.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK526072/',
				s: 'NCBI Bookshelf (StatPearls): Atrial Fibrillation'
			},
			{
				t: 'In which leads are atrial flutter waves usually easiest to see?',
				d: 'II, III, and aVF',
				c: 1,
				w: ['I and aVL', 'V5 and V6', 'aVR and aVL alone'],
				qd: 'II, III, and aVF',
				qw: ['I and aVL', 'V5 and V6', 'aVR and aVL alone'],
				e: 'StatPearls notes that typical flutter waves are most visible in the inferior leads II, III, and aVF. They may look like a sawtooth along the baseline.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK540985/',
				s: 'NCBI Bookshelf (StatPearls): Atrial Flutter'
			},
			{
				t: 'What rate range describes a junctional escape rhythm?',
				d: '40 to 60 beats per minute',
				c: 2,
				w: [
					'60 to 100 beats per minute',
					'20 to 40 beats per minute',
					'100 to 150 beats per minute'
				],
				qd: '40 to 60 beats per minute',
				qw: [
					'60 to 100 beats per minute',
					'20 to 40 beats per minute',
					'100 to 150 beats per minute'
				],
				e: "StatPearls describes junctional escape rhythm at 40 to 60 beats per minute, matching the AV node's intrinsic rate. It takes over when the SA node slows or fails.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK507715/',
				s: 'NCBI Bookshelf (StatPearls): Junctional Rhythm'
			},
			{
				t: 'What rate range describes an accelerated junctional rhythm?',
				d: '60 to 100 beats per minute',
				c: 2,
				w: [
					'40 to 60 beats per minute',
					'20 to 40 beats per minute',
					'Above 150 beats per minute'
				],
				qd: '60 to 100 beats per minute',
				qw: [
					'40 to 60 beats per minute',
					'20 to 40 beats per minute',
					'Above 150 beats per minute'
				],
				e: "An accelerated junctional rhythm runs at 60 to 100 beats per minute, faster than the AV node's usual rate. Over 100 is called junctional tachycardia.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK507715/',
				s: 'NCBI Bookshelf (StatPearls): Junctional Rhythm'
			},
			{
				t: 'How can the P wave appear in a junctional rhythm?',
				d: 'Inverted, hidden in the QRS, or after the QRS',
				c: 2,
				w: [
					'Upright and identical in front of every single QRS',
					'Replaced by a regular sawtooth pattern',
					'Taller than the QRS in every lead'
				],
				qd: 'Inverted, hidden in the QRS, or after the QRS',
				qw: [
					'Upright and identical in front of every single QRS',
					'Replaced by a regular sawtooth pattern',
					'Taller than the QRS in every lead'
				],
				e: 'Junctional impulses travel backward into the atria, so the P wave may be inverted, buried in the QRS, or seen after it. The QRS is usually narrow.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK507715/',
				s: 'NCBI Bookshelf (StatPearls): Junctional Rhythm'
			},
			{
				t: 'What does the QRS usually look like in a junctional rhythm?',
				d: 'Narrow, because the impulse uses normal pathways',
				c: 2,
				w: [
					'Wide and bizarre, like a PVC',
					'Absent, with a flat line between each pair of P waves',
					'Chaotic, with no clear complexes'
				],
				qd: 'Narrow, because the impulse uses normal pathways',
				qw: [
					'Wide and bizarre, like a PVC',
					'Absent, with a flat line between each pair of P waves',
					'Chaotic, with no clear complexes'
				],
				e: 'Junctional impulses travel down the normal His and bundle branch pathways, so the QRS is usually under 0.12 seconds. A wide QRS suggests a ventricular origin instead.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK507715/',
				s: 'NCBI Bookshelf (StatPearls): Junctional Rhythm'
			},
			{
				t: 'What does a premature ventricular contraction (PVC) look like on a strip?',
				d: 'An early, wide QRS with no P wave before it',
				c: 3,
				w: [
					'An early, narrow QRS with an upright P wave',
					'A late P wave with no QRS after it',
					'A sawtooth wave between two normal beats'
				],
				qd: 'An early, wide QRS with no P wave before it',
				qw: [
					'An early, narrow QRS with an upright P wave',
					'A late P wave with no QRS after it',
					'A sawtooth wave between two normal beats'
				],
				e: 'A PVC starts in the ventricles, so it comes early, has a wide and bizarre QRS, and has no P wave in front of it. A pause often follows.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK532991/',
				s: 'NCBI Bookshelf (StatPearls, archived): Premature Ventricular Contraction'
			},
			{
				t: 'How is ventricular tachycardia defined?',
				d: 'Three or more PVCs in a row at over 100 per minute',
				c: 3,
				w: [
					'Two PVCs in a row at a slow rate under 60 per minute',
					'A single PVC after every normal beat',
					'A wavy baseline with no QRS at all'
				],
				qd: 'Three or more PVCs in a row at over 100 per minute',
				qw: [
					'Two PVCs in a row at a slow rate under 60 per minute',
					'A single PVC after every normal beat',
					'A wavy baseline with no QRS at all'
				],
				e: 'StatPearls defines ventricular tachycardia as three or more consecutive ventricular beats at more than 100 per minute. It can be life threatening, especially without a pulse.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK537120/',
				s: 'NCBI Bookshelf (StatPearls): Ventricular Arrhythmias'
			},
			{
				t: 'Which rhythm shows chaotic waves with no identifiable QRS complexes?',
				d: 'Ventricular fibrillation',
				c: 3,
				w: ['Atrial fibrillation', 'Atrial flutter', 'Sinus tachycardia (fast)'],
				qd: 'Ventricular fibrillation',
				qw: ['Atrial fibrillation', 'Atrial flutter', 'Sinus tachycardia (fast)'],
				e: 'Ventricular fibrillation is disorganized electrical activity, so the heart cannot pump and there is no pulse. It needs immediate CPR and defibrillation.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK499899/',
				s: 'NCBI Bookshelf (StatPearls): Defibrillation'
			},
			{
				t: 'What does asystole look like on the monitor?',
				d: 'A flat line with no electrical activity',
				c: 3,
				w: [
					'Chaotic waves with no clear QRS',
					'Wide QRS complexes at about 150 per minute',
					'Sawtooth waves at about 300 per minute'
				],
				qd: 'A flat line with no electrical activity',
				qw: [
					'Chaotic waves with no clear QRS',
					'Wide QRS complexes at about 150 per minute',
					'Sawtooth waves at about 300 per minute'
				],
				e: 'Asystole is the absence of electrical activity. Before calling it, confirm leads are attached and check more than one lead, because a loose lead can mimic a flat line.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK430866/',
				s: 'NCBI Bookshelf (StatPearls): Asystole'
			},
			{
				t: 'Which two rhythms are treated with immediate defibrillation?',
				d: 'Ventricular fibrillation and pulseless VT',
				c: 3,
				w: [
					'Asystole and sinus bradycardia',
					'Atrial flutter and atrial fibrillation (A fib)',
					'First degree block and sinus arrhythmia'
				],
				qd: 'Ventricular fibrillation and pulseless VT',
				qw: [
					'Asystole and sinus bradycardia',
					'Atrial flutter and atrial fibrillation (A fib)',
					'First degree block and sinus arrhythmia'
				],
				e: 'StatPearls lists ventricular fibrillation and pulseless ventricular tachycardia as shockable rhythms. Asystole is not shockable and is managed with CPR and medications.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK499899/',
				s: 'NCBI Bookshelf (StatPearls): Defibrillation'
			},
			{
				t: 'Why is asystole not treated with a defibrillator shock?',
				d: 'There is no organized electrical activity to reset',
				c: 3,
				w: [
					'The shock would make the heart beat much faster than normal',
					'Asystole corrects itself within a few seconds',
					'The leads must be removed before a shock'
				],
				qd: 'There is no organized electrical activity to reset',
				qw: [
					'The shock would make the heart beat much faster than normal',
					'Asystole corrects itself within a few seconds',
					'The leads must be removed before a shock'
				],
				e: 'Defibrillation resets chaotic electrical activity so the SA node can take over. Asystole has no activity to reset, so care focuses on CPR and medications.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK430866/',
				s: 'NCBI Bookshelf (StatPearls): Asystole'
			},
			{
				t: 'What is the rate of an idioventricular rhythm?',
				d: 'Below 50 beats per minute',
				c: 3,
				w: [
					'60 to 100 beats per minute',
					'100 to 150 beats per minute',
					'Above 150 beats per minute'
				],
				qd: 'Below 50 beats per minute',
				qw: [
					'60 to 100 beats per minute',
					'100 to 150 beats per minute',
					'Above 150 beats per minute'
				],
				e: 'An idioventricular rhythm comes from the ventricles at a rate under 50 beats per minute, with wide QRS complexes. A rate of 50 to 110 is called accelerated idioventricular rhythm.',
				u: 'https://pubmed.ncbi.nlm.nih.gov/32119407/',
				s: 'PubMed (StatPearls): Idioventricular Rhythm'
			},
			{
				t: 'What rate range describes accelerated idioventricular rhythm?',
				d: '50 to 110 beats per minute',
				c: 3,
				w: [
					'20 to 40 beats per minute',
					'150 to 250 beats per minute',
					'Under 20 beats per minute'
				],
				qd: '50 to 110 beats per minute',
				qw: [
					'20 to 40 beats per minute',
					'150 to 250 beats per minute',
					'Under 20 beats per minute'
				],
				e: 'Accelerated idioventricular rhythm is a ventricular rhythm at 50 to 110 beats per minute. It often appears after blood flow is restored to the heart during a heart attack.',
				u: 'https://pubmed.ncbi.nlm.nih.gov/32119407/',
				s: 'PubMed (StatPearls): Idioventricular Rhythm'
			},
			{
				t: 'Which rhythm is a polymorphic ventricular tachycardia linked to a long QT interval?',
				d: 'Torsades de pointes',
				c: 3,
				w: ['Atrial flutter', 'Junctional tachycardia', 'Wenckebach block'],
				qd: 'Torsades de pointes',
				qw: ['Atrial flutter', 'Junctional tachycardia', 'Wenckebach block'],
				e: 'Torsades de pointes is a polymorphic ventricular tachycardia in which the QRS appears to twist around the baseline. A prolonged QT interval is the main risk factor.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK441860/',
				s: 'NCBI Bookshelf (StatPearls): Long QT Syndrome'
			},
			{
				t: 'What should you check first when the monitor suddenly shows a flat line?',
				d: 'Check the patient and confirm the leads are attached',
				c: 3,
				w: [
					'Start recording a full 12 lead ECG right away instead',
					'Turn the monitor gain all the way down to zero',
					'Wait a few minutes for the rhythm to return'
				],
				qd: 'Check the patient and confirm the leads are attached',
				qw: [
					'Start recording a full 12 lead ECG right away instead',
					'Turn the monitor gain all the way down to zero',
					'Wait a few minutes for the rhythm to return'
				],
				e: "A flat line can be true asystole or a disconnected lead. Check the patient's responsiveness and pulse, and confirm the leads in more than one view.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK430866/',
				s: 'NCBI Bookshelf (StatPearls): Asystole'
			},
			{
				t: 'Which feature defines first degree AV block?',
				d: 'A PR interval longer than 0.20 seconds',
				c: 4,
				w: [
					'A PR interval shorter than 0.12 seconds',
					'P waves that fail to reach the ventricles',
					'A QRS wider than 0.12 seconds'
				],
				qd: 'A PR interval longer than 0.20 seconds',
				qw: [
					'A PR interval shorter than 0.12 seconds',
					'P waves that fail to reach the ventricles',
					'A QRS wider than 0.12 seconds'
				],
				e: 'StatPearls defines first degree AV block as a PR interval longer than 200 milliseconds with every P wave conducted. It usually causes no symptoms.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK448164/',
				s: 'NCBI Bookshelf (StatPearls): First-Degree Atrioventricular Block'
			},
			{
				t: 'Which heart block shows a PR interval that lengthens until a QRS is dropped?',
				d: 'Second degree type I (Wenckebach)',
				c: 4,
				w: [
					'Second degree type II',
					'Third degree (complete) heart block',
					'First degree AV block (long PR)'
				],
				qd: 'Second degree type I (Wenckebach)',
				qw: [
					'Second degree type II',
					'Third degree (complete) heart block',
					'First degree AV block (long PR)'
				],
				e: 'In second degree type I block, the PR gets longer with each beat until a P wave is not conducted. The cycle then repeats.',
				u: 'https://medlineplus.gov/ency/article/007658.htm',
				s: 'MedlinePlus: Heart Block'
			},
			{
				t: 'Which heart block drops a QRS suddenly without any PR lengthening?',
				d: 'Second degree type II',
				c: 4,
				w: [
					'Second degree type I (Wenckebach)',
					'First degree AV block',
					'Sinus arrhythmia'
				],
				qd: 'Second degree type II',
				qw: [
					'Second degree type I (Wenckebach)',
					'First degree AV block',
					'Sinus arrhythmia'
				],
				e: 'In second degree type II block, the PR stays constant and some P waves suddenly fail to conduct. It can progress to complete heart block and often needs a pacemaker.',
				u: 'https://medlineplus.gov/ency/article/007658.htm',
				s: 'MedlinePlus: Heart Block'
			},
			{
				t: 'Which heart block shows P waves and QRS complexes beating independently?',
				d: 'Third degree (complete) block',
				c: 4,
				w: [
					'Second degree type I block',
					'First degree AV block',
					'Second degree type II block (Mobitz)'
				],
				qd: 'Third degree (complete) block',
				qw: [
					'Second degree type I block',
					'First degree AV block',
					'Second degree type II block (Mobitz)'
				],
				e: 'In complete heart block, no atrial impulses reach the ventricles. The atria and ventricles each keep their own rate, so P waves and QRS complexes have no fixed relationship.',
				u: 'https://medlineplus.gov/ency/article/007658.htm',
				s: 'MedlinePlus: Heart Block'
			},
			{
				t: 'Why is complete heart block dangerous?',
				d: 'The ventricles rely on a slow backup pacemaker',
				c: 4,
				w: [
					'The atria stop contracting altogether',
					'The heart rate rises to well above 200 per minute',
					'The PR interval becomes too short to measure'
				],
				qd: 'The ventricles rely on a slow backup pacemaker',
				qw: [
					'The atria stop contracting altogether',
					'The heart rate rises to well above 200 per minute',
					'The PR interval becomes too short to measure'
				],
				e: 'In complete block, a junctional or ventricular escape rhythm paces the ventricles, often slowly. MedlinePlus notes it may cause fainting and usually needs a pacemaker.',
				u: 'https://medlineplus.gov/ency/article/007658.htm',
				s: 'MedlinePlus: Heart Block'
			},
			{
				t: 'Which heart block usually causes no symptoms and needs no treatment by itself?',
				d: 'First degree AV block',
				c: 4,
				w: [
					'Third degree (complete) block',
					'Second degree type II block',
					'Ventricular fibrillation'
				],
				qd: 'First degree AV block',
				qw: [
					'Third degree (complete) block',
					'Second degree type II block',
					'Ventricular fibrillation'
				],
				e: 'First degree AV block only delays conduction; every impulse still reaches the ventricles. StatPearls notes it is usually benign but should be noted on the report.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK448164/',
				s: 'NCBI Bookshelf (StatPearls): First-Degree Atrioventricular Block'
			}
		]
	},
	{
		slug: 'ekg-prep-artifacts-study',
		cert: 'ekg',
		title: 'Patient Prep, Artifacts & Troubleshooting Study Guide (Handout)',
		label: 'EKG: Patient Prep, Artifacts & Troubleshooting (Handout)',
		lede: 'Getting a clean tracing: patient prep, skin and electrode contact, artifact types, and lead errors.',
		categories: [
			'Patient preparation',
			'Skin prep and electrode contact',
			'Artifacts and interference',
			'Lead errors and response'
		],
		cards: [
			{
				t: 'What should you do before placing electrodes on a patient?',
				d: 'Identify the patient and explain the test',
				c: 0,
				w: [
					'Ask the patient to hold their breath',
					'Have the patient walk to raise the heart rate',
					'Apply lotion to help the electrodes stick'
				],
				qd: 'Identify the patient and explain the test',
				qw: [
					'Ask the patient to hold their breath',
					'Have the patient walk to raise the heart rate',
					'Apply lotion to help the electrodes stick'
				],
				e: 'Confirming identity and explaining the procedure helps the patient relax and cooperate. MedlinePlus notes an ECG is painless, which is worth telling an anxious patient.',
				u: 'https://medlineplus.gov/ency/article/003868.htm',
				s: 'MedlinePlus: Electrocardiogram'
			},
			{
				t: 'In which position is a patient usually placed for a resting 12-lead ECG?',
				d: 'Lying flat on the back (supine)',
				c: 0,
				w: [
					'Standing with arms raised overhead',
					'Sitting upright with legs crossed',
					'Lying on the stomach (prone)'
				],
				qd: 'Lying flat on the back (supine)',
				qw: [
					'Standing with arms raised overhead',
					'Sitting upright with legs crossed',
					'Lying on the stomach (prone)'
				],
				e: 'MedlinePlus describes the patient lying down for the test. A supine, relaxed position reduces muscle artifact and gives a steady tracing.',
				u: 'https://medlineplus.gov/ency/article/003868.htm',
				s: 'MedlinePlus: Electrocardiogram'
			},
			{
				t: 'What should a patient be told to do during the recording?',
				d: 'Lie still, breathe normally, and not talk',
				c: 0,
				w: [
					'Take deep breaths and hold each one',
					'Squeeze both fists to keep the arms steady',
					'Cough once at the start of the strip'
				],
				qd: 'Lie still, breathe normally, and not talk',
				qw: [
					'Take deep breaths and hold each one',
					'Squeeze both fists to keep the arms steady',
					'Cough once at the start of the strip'
				],
				e: 'Movement, talking, and muscle tension all add artifact to the tracing. MedlinePlus notes that the patient should stay still during the test.',
				u: 'https://medlineplus.gov/ency/article/003868.htm',
				s: 'MedlinePlus: Electrocardiogram'
			},
			{
				t: "Why should a patient's arms rest at the sides with legs uncrossed?",
				d: 'To relax the muscles and reduce artifact',
				c: 0,
				w: [
					'To make the heart beat more slowly',
					'To bring the electrodes closer to the heart',
					'To keep the lead wires from tangling'
				],
				qd: 'To relax the muscles and reduce artifact',
				qw: [
					'To make the heart beat more slowly',
					'To bring the electrodes closer to the heart',
					'To keep the lead wires from tangling'
				],
				e: 'Tense or crossed limbs cause muscle activity that shows up as somatic tremor. A relaxed position gives a cleaner baseline.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'Is an ECG a painful test for the patient?',
				d: "No, it only records the heart's own signals",
				c: 0,
				w: [
					'Yes, a small current is sent into the heart',
					'Yes, the electrodes pierce the outer layer of skin',
					'No, but it requires numbing medicine first'
				],
				qd: "No, it only records the heart's own signals",
				qw: [
					'Yes, a small current is sent into the heart',
					'Yes, the electrodes pierce the outer layer of skin',
					'No, but it requires numbing medicine first'
				],
				e: "MedlinePlus explains that an ECG is painless and no electricity is sent through the body. The electrodes simply record the heart's electrical activity.",
				u: 'https://medlineplus.gov/ency/article/003868.htm',
				s: 'MedlinePlus: Electrocardiogram'
			},
			{
				t: 'What should you ask a patient to remove before a 12-lead ECG?',
				d: 'Clothing and jewelry over the chest and limbs',
				c: 0,
				w: [
					'Glasses and hearing aids worn on the head too',
					'Shoes and socks from both feet',
					'Bandages placed after earlier blood draws'
				],
				qd: 'Clothing and jewelry over the chest and limbs',
				qw: [
					'Glasses and hearing aids worn on the head too',
					'Shoes and socks from both feet',
					'Bandages placed after earlier blood draws'
				],
				e: 'Electrodes need direct contact with the skin at the chest and limb sites. Removing clothing and jewelry from those areas allows correct placement.',
				u: 'https://medlineplus.gov/ency/article/003868.htm',
				s: 'MedlinePlus: Electrocardiogram'
			},
			{
				t: 'Why should you tell a patient that an ECG does not send electricity into the body?',
				d: 'It eases fear and helps the patient relax',
				c: 0,
				w: [
					'It is required before every lab draw',
					'It means the electrodes need no skin prep',
					'It lets the patient keep the leads on later'
				],
				qd: 'It eases fear and helps the patient relax',
				qw: [
					'It is required before every lab draw',
					'It means the electrodes need no skin prep',
					'It lets the patient keep the leads on later'
				],
				e: 'MedlinePlus notes no electricity is sent through the body during an ECG. Reassuring an anxious patient reduces tension and muscle artifact.',
				u: 'https://medlineplus.gov/ency/article/003868.htm',
				s: 'MedlinePlus: Electrocardiogram'
			},
			{
				t: 'Why should skin be cleaned and dried before applying electrodes?',
				d: 'Oil and moisture weaken electrode contact',
				c: 1,
				w: [
					'Clean skin makes the heart signal stronger',
					'Drying the skin makes the test less painful',
					"Moist skin changes the patient's heart rate"
				],
				qd: 'Oil and moisture weaken electrode contact',
				qw: [
					'Clean skin makes the heart signal stronger',
					'Drying the skin makes the test less painful',
					"Moist skin changes the patient's heart rate"
				],
				e: 'Poor skin contact is a leading cause of noisy tracings. Removing oil and lotion and drying the skin help each electrode stick firmly.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6932211/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Technical Mistakes during the Acquisition of the ECG'
			},
			{
				t: 'What should you do if heavy chest hair keeps an electrode from sticking?',
				d: 'Clip the hair so the electrode lies flat',
				c: 1,
				w: [
					'Place the electrode on top of the hair anyway',
					"Move the electrode to the patient's back",
					'Tape the lead wire over the electrode'
				],
				qd: 'Clip the hair so the electrode lies flat',
				qw: [
					'Place the electrode on top of the hair anyway',
					"Move the electrode to the patient's back",
					'Tape the lead wire over the electrode'
				],
				e: 'Hair keeps the electrode from making full contact and causes artifact. Clipping the area allows the electrode to lie flat at the correct landmark.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6932211/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Technical Mistakes during the Acquisition of the ECG'
			},
			{
				t: 'What problem can dried out electrode gel cause?',
				d: 'Poor contact and a noisy tracing',
				c: 1,
				w: [
					'A false reading of a slow heart rate',
					'Skin burns during the recording',
					'A reversed lead I on the printout'
				],
				qd: 'Poor contact and a noisy tracing',
				qw: [
					'A false reading of a slow heart rate',
					'Skin burns during the recording',
					'A reversed lead I on the printout'
				],
				e: 'Dry gel cannot conduct the signal well, which causes a wandering or noisy baseline. Use fresh electrodes from a sealed package and check expiration dates.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6932211/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Technical Mistakes during the Acquisition of the ECG'
			},
			{
				t: 'When placing an electrode, what helps it make good contact?',
				d: 'Pressing it firmly onto dry skin',
				c: 1,
				w: [
					'Placing it over a bony prominence',
					'Wetting it with tap water first',
					'Stretching the skin tightly with tape'
				],
				qd: 'Pressing it firmly onto dry skin',
				qw: [
					'Placing it over a bony prominence',
					'Wetting it with tap water first',
					'Stretching the skin tightly with tape'
				],
				e: 'Firm pressure on prepared skin gives the electrode full contact. Loose electrodes cause baseline drift and spikes that can mimic arrhythmias.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6932211/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Technical Mistakes during the Acquisition of the ECG'
			},
			{
				t: 'Where should limb electrodes be placed for a resting 12-lead ECG?',
				d: 'On fleshy parts of the limbs, away from bone',
				c: 1,
				w: [
					'Directly over the elbows and kneecaps',
					'On the palms of the hands and soles of the feet',
					'Over the shoulder blades and hips'
				],
				qd: 'On fleshy parts of the limbs, away from bone',
				qw: [
					'Directly over the elbows and kneecaps',
					'On the palms of the hands and soles of the feet',
					'Over the shoulder blades and hips'
				],
				e: 'Limb electrodes work best on fleshy areas of the limbs, away from bone and large muscles that may tense. This reduces artifact.',
				u: 'https://stacks.cdc.gov/view/cdc/46868',
				s: 'CDC Stacks: NHANES III Electrocardiogram Procedures Manual'
			},
			{
				t: 'Why should electrodes come from a sealed, unexpired package?',
				d: 'Old electrodes can dry out and lose contact',
				c: 1,
				w: [
					'New electrodes send a stronger current',
					'Expired electrodes make the heart beat irregularly',
					'Sealed electrodes need no skin prep'
				],
				qd: 'Old electrodes can dry out and lose contact',
				qw: [
					'New electrodes send a stronger current',
					'Expired electrodes make the heart beat irregularly',
					'Sealed electrodes need no skin prep'
				],
				e: 'Electrode gel dries over time, which weakens skin contact and adds artifact. Fresh electrodes from a sealed package give a steadier signal.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6932211/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Technical Mistakes during the Acquisition of the ECG'
			},
			{
				t: 'Why should electrodes be placed at exact anatomical landmarks?',
				d: 'Small shifts can change the waveforms',
				c: 1,
				w: [
					'Exact placement makes the test less painful',
					'The machine refuses to print if placement is off',
					'Landmarks keep the gel from drying out'
				],
				qd: 'Small shifts can change the waveforms',
				qw: [
					'Exact placement makes the test less painful',
					'The machine refuses to print if placement is off',
					'Landmarks keep the gel from drying out'
				],
				e: 'Each lead views the heart from a fixed point, so even small shifts can change wave shapes. Studies link misplacement to diagnostic errors.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10902517/',
				s: 'PubMed Central (Cureus): ECG Changes Simulated by Improper Electrode Placement'
			},
			{
				t: 'Which artifact looks like fine, irregular spikes from muscle tension or shivering?',
				d: 'Somatic tremor',
				c: 2,
				w: ['60 cycle interference', 'Wandering baseline', 'Atrial flutter'],
				qd: 'Somatic tremor',
				qw: ['60 cycle interference', 'Wandering baseline', 'Atrial flutter'],
				e: 'Somatic tremor comes from skeletal muscle activity, such as shivering, tension, or a tremor. Helping the patient relax and stay warm reduces it.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'Which artifact causes a thick, regular, fuzzy baseline from nearby electrical equipment?',
				d: '60 cycle (AC) interference',
				c: 2,
				w: ['Somatic tremor', 'Wandering baseline drift', 'Ventricular fibrillation (VF)'],
				qd: '60 cycle (AC) interference',
				qw: ['Somatic tremor', 'Wandering baseline drift', 'Ventricular fibrillation (VF)'],
				e: 'Alternating current from nearby devices creates a regular, fuzzy pattern along the baseline. Unplug nearby equipment not in use and keep cables away from cords.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'Which artifact causes the baseline to drift slowly up and down?',
				d: 'Wandering baseline',
				c: 2,
				w: ['60 cycle interference', 'Somatic tremor', 'Sinus arrhythmia'],
				qd: 'Wandering baseline',
				qw: ['60 cycle interference', 'Somatic tremor', 'Sinus arrhythmia'],
				e: 'A wandering baseline often comes from breathing, movement, or loose electrodes. Checking contact and asking the patient to breathe gently can steady it.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'Why can artifacts be dangerous to misread?',
				d: 'They can mimic serious arrhythmias such as VT',
				c: 2,
				w: [
					'They damage the ECG machine if left alone',
					"They change the patient's actual heart rhythm",
					"They make the patient's skin itch"
				],
				qd: 'They can mimic serious arrhythmias such as VT',
				qw: [
					'They damage the ECG machine if left alone',
					"They change the patient's actual heart rhythm",
					"They make the patient's skin itch"
				],
				e: 'Artifacts can look like ventricular tachycardia or fibrillation and lead to unneeded treatment. Always check the patient before reacting to the monitor.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'What is a likely fix for 60 cycle interference?',
				d: 'Unplug nearby devices and reroute the cables',
				c: 2,
				w: [
					'Ask the patient to take a series of deep breaths',
					'Turn up the speed of the ECG paper to 50 mm/s',
					"Move every electrode to the patient's back"
				],
				qd: 'Unplug nearby devices and reroute the cables',
				qw: [
					'Ask the patient to take a series of deep breaths',
					'Turn up the speed of the ECG paper to 50 mm/s',
					"Move every electrode to the patient's back"
				],
				e: 'AC interference comes from electrical equipment near the patient. Unplugging unused devices and keeping lead wires away from power cords usually clears it.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'What can help reduce somatic tremor in a cold, shivering patient?',
				d: 'Offer a blanket and help the patient relax',
				c: 2,
				w: [
					'Ask the patient to tense the arms',
					'Raise the head of the bed to 90 degrees',
					"Place the electrodes over the patient's bones"
				],
				qd: 'Offer a blanket and help the patient relax',
				qw: [
					'Ask the patient to tense the arms',
					'Raise the head of the bed to 90 degrees',
					"Place the electrodes over the patient's bones"
				],
				e: 'Shivering creates muscle artifact. Keeping the patient warm and relaxed reduces somatic tremor and gives a cleaner tracing.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'How does a loose electrode usually show up on the tracing?',
				d: 'As drift or sudden spikes in that lead',
				c: 2,
				w: [
					'As a perfectly flat line in all 12 leads',
					'As a slower heart rate in every lead',
					'As an upright P wave before each QRS'
				],
				qd: 'As drift or sudden spikes in that lead',
				qw: [
					'As a perfectly flat line in all 12 leads',
					'As a slower heart rate in every lead',
					'As an upright P wave before each QRS'
				],
				e: 'A loose electrode moves against the skin and creates drift, spikes, or a lost signal in the leads that use it. Pressing it back on or replacing it usually fixes the problem.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'What does a patient talking or moving during the test do to the tracing?',
				d: 'Adds muscle artifact to the baseline',
				c: 2,
				w: [
					'Lowers the true heart rate on the strip',
					'Changes the color of the printed grid',
					'Makes the P waves larger in every lead'
				],
				qd: 'Adds muscle artifact to the baseline',
				qw: [
					'Lowers the true heart rate on the strip',
					'Changes the color of the printed grid',
					'Makes the P waves larger in every lead'
				],
				e: 'Talking and movement use skeletal muscles whose electrical activity shows up as artifact. Asking the patient to stay still and quiet gives a cleaner recording.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'What happens to lead I when the arm electrodes are swapped?',
				d: 'P, QRS, and T in lead I turn negative',
				c: 3,
				w: [
					'Lead I shows a flat line with no waves',
					'Lead I shows a much faster heart rate',
					'Lead I becomes identical to V6'
				],
				qd: 'P, QRS, and T in lead I turn negative',
				qw: [
					'Lead I shows a flat line with no waves',
					'Lead I shows a much faster heart rate',
					'Lead I becomes identical to V6'
				],
				e: 'Arm lead reversal inverts lead I in sinus rhythm and swaps aVR with aVL. This can falsely suggest a heart problem, so recheck wire placement.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6932211/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Technical Mistakes during the Acquisition of the ECG'
			},
			{
				t: 'Which chest lead placement error is the most common?',
				d: 'Placing V1 and V2 too high on the chest',
				c: 3,
				w: [
					'Placing V6 at the posterior axillary line',
					'Placing V4 in the third intercostal space',
					'Placing V3 to the right of the sternum'
				],
				qd: 'Placing V1 and V2 too high on the chest',
				qw: [
					'Placing V6 at the posterior axillary line',
					'Placing V4 in the third intercostal space',
					'Placing V3 to the right of the sternum'
				],
				e: 'Studies of ECG errors find that V1 and V2 are most often placed above the fourth intercostal space. This can change the waveforms and lead to a wrong reading.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10902517/',
				s: 'PubMed Central (Cureus): ECG Changes Simulated by Improper Electrode Placement'
			},
			{
				t: 'Why can misplaced chest electrodes cause a wrong interpretation?',
				d: 'They change wave shapes and mimic disease',
				c: 3,
				w: [
					"They slow down the patient's actual heart rate",
					'They stop the machine from printing the strip',
					'They cause the patient to feel chest pain'
				],
				qd: 'They change wave shapes and mimic disease',
				qw: [
					"They slow down the patient's actual heart rate",
					'They stop the machine from printing the strip',
					'They cause the patient to feel chest pain'
				],
				e: 'Chest leads view the heart from fixed points, so moving an electrode changes the waveforms. Misplacement can mimic old infarction or other changes.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10902517/',
				s: 'PubMed Central (Cureus): ECG Changes Simulated by Improper Electrode Placement'
			},
			{
				t: 'What is the first step when the monitor shows what looks like ventricular fibrillation?',
				d: "Check the patient's response and pulse",
				c: 3,
				w: [
					'Reprint the strip and file it in the chart',
					'Turn off the monitor alarm and wait',
					'Replace all of the electrodes first'
				],
				qd: "Check the patient's response and pulse",
				qw: [
					'Reprint the strip and file it in the chart',
					'Turn off the monitor alarm and wait',
					'Replace all of the electrodes first'
				],
				e: 'Artifact can mimic ventricular fibrillation, but a real arrest needs immediate action. Check the patient first, then troubleshoot the equipment if the patient is fine.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK499899/',
				s: 'NCBI Bookshelf (StatPearls): Defibrillation'
			},
			{
				t: 'If a tracing looks unexpected, what should you check before repeating it?',
				d: 'The wire colors and electrode landmarks',
				c: 3,
				w: [
					"The patient's last meal and fluid intake",
					'The brand of the ECG paper roll',
					'The time of day the test was ordered'
				],
				qd: 'The wire colors and electrode landmarks',
				qw: [
					"The patient's last meal and fluid intake",
					'The brand of the ECG paper roll',
					'The time of day the test was ordered'
				],
				e: 'Lead reversal and misplacement are common technical mistakes. Rechecking colors and landmarks before repeating the test prevents misdiagnosis.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6932211/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Technical Mistakes during the Acquisition of the ECG'
			},
			{
				t: 'What should be done with a completed ECG tracing?',
				d: 'Label and report it per facility policy',
				c: 3,
				w: [
					'Discard it if the rhythm looks normal',
					'Give it to the patient to interpret at home',
					'Keep it in the machine until the next shift'
				],
				qd: 'Label and report it per facility policy',
				qw: [
					'Discard it if the rhythm looks normal',
					'Give it to the patient to interpret at home',
					'Keep it in the machine until the next shift'
				],
				e: "A completed tracing needs correct patient identification and timely handoff for review. Follow the facility's policy for labeling and reporting.",
				u: 'https://stacks.cdc.gov/view/cdc/46868',
				s: 'CDC Stacks: NHANES III Electrocardiogram Procedures Manual'
			},
			{
				t: 'If the patient is fine but the strip shows a chaotic pattern, what comes next?',
				d: 'Troubleshoot the skin, electrodes, and wires',
				c: 3,
				w: [
					'Start CPR and call for a defibrillator',
					'Ask the patient to exercise to raise the heart rate',
					'Document the strip as ventricular fibrillation'
				],
				qd: 'Troubleshoot the skin, electrodes, and wires',
				qw: [
					'Start CPR and call for a defibrillator',
					'Ask the patient to exercise to raise the heart rate',
					'Document the strip as ventricular fibrillation'
				],
				e: 'A responsive patient with a pulse cannot be in true ventricular fibrillation. Work through skin prep, electrode contact, and wire connections to remove the artifact.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6931710/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Main Artifacts in Electrocardiography'
			},
			{
				t: 'What should you do if a lead wire is connected to the wrong electrode?',
				d: 'Reconnect it correctly and repeat the tracing',
				c: 3,
				w: [
					'Note the error and send the strip in as it is',
					'Leave it, since the machine corrects it',
					'Remove that electrode and record 11 leads'
				],
				qd: 'Reconnect it correctly and repeat the tracing',
				qw: [
					'Note the error and send the strip in as it is',
					'Leave it, since the machine corrects it',
					'Remove that electrode and record 11 leads'
				],
				e: 'Swapped wires change the waveforms and can suggest a false diagnosis. Fix the connection and record a new tracing before it is reviewed.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6932211/',
				s: 'PubMed Central (Annals of Noninvasive Electrocardiology): Technical Mistakes during the Acquisition of the ECG'
			}
		]
	},
	{
		slug: 'ccma-patient-rights-hipaa-study',
		cert: 'ccma',
		title: "Patients' Rights, Advance Directives & HIPAA Study Guide (Handout)",
		label: "CMA: Patients' Rights, Advance Directives & HIPAA (Handout)",
		lede: 'Patient rights, advance directives and the PSDA, HIPAA privacy, HITECH, and GINA from CMA chapter 2.',
		categories: [
			"Patients' rights",
			'Advance directives',
			'HIPAA Privacy Rule',
			'HITECH and GINA'
		],
		cards: [
			{
				t: 'Which right lets a patient decline a treatment that a provider recommends?',
				d: 'The right to refuse treatment',
				c: 0,
				w: [
					'The right to a second opinion',
					'The right to see the bill',
					'The right to choose a room'
				],
				qd: 'The right to refuse treatment',
				qw: [
					'The right to a second opinion',
					'The right to see the bill',
					'The right to choose a room'
				],
				e: 'Competent adults may accept or refuse recommended treatment after being informed of the risks. StatPearls lists the right to refuse care among core patient rights.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK538279/',
				s: 'NCBI Bookshelf (StatPearls): Patient Rights'
			},
			{
				t: "In what year did the American Hospital Association adopt its Patient's Bill of Rights?",
				d: '1973',
				c: 0,
				w: ['1991', '1996', '2009'],
				qd: '1973',
				qw: ['1991', '1996', '2009'],
				e: "The AHA adopted a Patient's Bill of Rights in 1973. It laid out expectations such as respectful care, information, and the right to make decisions.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK538279/',
				s: 'NCBI Bookshelf (StatPearls): Patient Rights'
			},
			{
				t: 'What information must a patient receive to make an informed decision about treatment?',
				d: 'The diagnosis, options, risks, and benefits',
				c: 0,
				w: [
					"The provider's salary and job history",
					'A list of other patients with the same illness',
					'The names of every staff member on duty'
				],
				qd: 'The diagnosis, options, risks, and benefits',
				qw: [
					"The provider's salary and job history",
					'A list of other patients with the same illness',
					'The names of every staff member on duty'
				],
				e: 'Patients have the right to understandable information about their condition and the risks, benefits, and alternatives of treatment. This is the basis of informed consent.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK538279/',
				s: 'NCBI Bookshelf (StatPearls): Patient Rights'
			},
			{
				t: "Who has the right to see and get a copy of a patient's own medical record?",
				d: 'The patient, with limited exceptions',
				c: 0,
				w: [
					"The patient's employer, on request",
					'A family member who calls the front desk',
					"The patient's neighbor with a note"
				],
				qd: 'The patient, with limited exceptions',
				qw: [
					"The patient's employer, on request",
					'A family member who calls the front desk',
					"The patient's neighbor with a note"
				],
				e: 'HHS explains that the Privacy Rule gives individuals the right to inspect and obtain a copy of their records, with limited exceptions. They may also request corrections.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: 'What may a patient do if they find an error in their medical record?',
				d: 'Ask the provider to amend the record',
				c: 0,
				w: [
					'Delete the incorrect entry from the record',
					'Rewrite the chart note themselves',
					'Have the whole record destroyed'
				],
				qd: 'Ask the provider to amend the record',
				qw: [
					'Delete the incorrect entry from the record',
					'Rewrite the chart note themselves',
					'Have the whole record destroyed'
				],
				e: 'Under the Privacy Rule, individuals may request that a covered entity amend inaccurate or incomplete information. The entity must act on the request within set time limits.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: 'What is an advance directive?',
				d: 'A legal document stating future care wishes',
				c: 1,
				w: [
					"A doctor's order for a lab test",
					'A bill sent after a hospital stay',
					'A form that transfers records to a new clinic'
				],
				qd: 'A legal document stating future care wishes',
				qw: [
					"A doctor's order for a lab test",
					'A bill sent after a hospital stay',
					'A form that transfers records to a new clinic'
				],
				e: "MedlinePlus describes advance directives as legal documents that state a person's wishes if they cannot speak for themselves. Living wills and health care powers of attorney are the main types.",
				u: 'https://medlineplus.gov/ency/patientinstructions/000472.htm',
				s: 'MedlinePlus: Advance Care Directives'
			},
			{
				t: 'Which advance directive states which treatments a person wants or refuses at the end of life?',
				d: 'A living will (health care directive)',
				c: 1,
				w: [
					'A durable power of attorney for finances',
					'A last will and testament',
					'A HIPAA authorization'
				],
				qd: 'A living will (health care directive)',
				qw: [
					'A durable power of attorney for finances',
					'A last will and testament',
					'A HIPAA authorization'
				],
				e: 'NIA explains that a living will records wishes about treatments such as CPR, ventilators, and tube feeding. It takes effect only when the person cannot decide for themselves.',
				u: 'https://www.nia.nih.gov/health/advance-care-planning/advance-care-planning-advance-directives-health-care',
				s: 'NIA: Advance Care Planning, Advance Directives for Health Care'
			},
			{
				t: 'What does a durable power of attorney for health care do?',
				d: 'Names an agent to make health decisions',
				c: 1,
				w: [
					"Gives a bank control of the patient's money",
					'Orders staff to start CPR in all cases',
					'Releases records to an insurance company'
				],
				qd: 'Names an agent to make health decisions',
				qw: [
					"Gives a bank control of the patient's money",
					'Orders staff to start CPR in all cases',
					'Releases records to an insurance company'
				],
				e: 'A durable power of attorney for health care names a health care agent, or proxy. NIA notes this person makes medical decisions when the patient cannot.',
				u: 'https://www.nia.nih.gov/health/advance-care-planning/advance-care-planning-advance-directives-health-care',
				s: 'NIA: Advance Care Planning, Advance Directives for Health Care'
			},
			{
				t: 'What does a do not resuscitate (DNR) order tell the care team?',
				d: 'Do not start CPR if breathing or the heart stops',
				c: 1,
				w: [
					'Do not give the patient pain medicine or IV fluids',
					'Do not let family members visit the patient',
					"Do not share the patient's records with anyone"
				],
				qd: 'Do not start CPR if breathing or the heart stops',
				qw: [
					'Do not give the patient pain medicine or IV fluids',
					'Do not let family members visit the patient',
					"Do not share the patient's records with anyone"
				],
				e: 'NIA describes a DNR order as an instruction not to attempt CPR if the heart or breathing stops. It does not mean other care is withheld.',
				u: 'https://www.nia.nih.gov/health/advance-care-planning/advance-care-planning-advance-directives-health-care',
				s: 'NIA: Advance Care Planning, Advance Directives for Health Care'
			},
			{
				t: 'When does the Patient Self-Determination Act take effect for a hospital patient?',
				d: 'At admission, when rights must be explained',
				c: 1,
				w: [
					'At discharge, when the final bill is sent',
					'When the patient turns 65 and joins Medicare',
					'When a court orders an evaluation'
				],
				qd: 'At admission, when rights must be explained',
				qw: [
					'At discharge, when the final bill is sent',
					'When the patient turns 65 and joins Medicare',
					'When a court orders an evaluation'
				],
				e: 'Under 42 CFR Part 489, facilities must give adults written information about advance directive rights at admission. The law took effect on December 1, 1991.',
				u: 'https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-G/part-489/subpart-I',
				s: 'eCFR: Advance Directives (42 CFR Part 489, Subpart I)'
			},
			{
				t: 'What date did the Patient Self-Determination Act take effect?',
				d: 'December 1, 1991',
				c: 1,
				w: ['July 4, 1973', 'August 21, 1996', 'February 17, 2009'],
				qd: 'December 1, 1991',
				qw: ['July 4, 1973', 'August 21, 1996', 'February 17, 2009'],
				e: 'The Patient Self-Determination Act took effect on December 1, 1991. It applies to facilities that take Medicare or Medicaid.',
				u: 'https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-G/part-489/subpart-I',
				s: 'eCFR: Advance Directives (42 CFR Part 489, Subpart I)'
			},
			{
				t: 'Under the PSDA, what must a facility record about each adult patient?',
				d: 'Whether the patient has an advance directive',
				c: 1,
				w: [
					"The patient's income and tax status",
					"The patient's religious beliefs and practices",
					"The names of the patient's employers"
				],
				qd: 'Whether the patient has an advance directive',
				qw: [
					"The patient's income and tax status",
					"The patient's religious beliefs and practices",
					"The names of the patient's employers"
				],
				e: 'The federal rule requires facilities to document in the medical record whether the person has executed an advance directive. They may not condition care on having one.',
				u: 'https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-G/part-489/subpart-I',
				s: 'eCFR: Advance Directives (42 CFR Part 489, Subpart I)'
			},
			{
				t: 'May a facility refuse care because a patient has not signed an advance directive?',
				d: 'No, care may not depend on having one',
				c: 1,
				w: [
					'Yes, if the patient is over 65',
					'Yes, if the attending doctor requests it',
					'No, unless the bill is unpaid'
				],
				qd: 'No, care may not depend on having one',
				qw: [
					'Yes, if the patient is over 65',
					'Yes, if the attending doctor requests it',
					'No, unless the bill is unpaid'
				],
				e: '42 CFR 489.102 bars facilities from conditioning care or discriminating based on whether a person has an advance directive. Patients may choose not to make one.',
				u: 'https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-G/part-489/subpart-I',
				s: 'eCFR: Advance Directives (42 CFR Part 489, Subpart I)'
			},
			{
				t: 'What does PHI stand for under HIPAA?',
				d: 'Protected health information',
				c: 2,
				w: [
					'Personal hospital invoice number',
					'Public health insurance',
					'Patient history index'
				],
				qd: 'Protected health information',
				qw: [
					'Personal hospital invoice number',
					'Public health insurance',
					'Patient history index'
				],
				e: 'HHS defines protected health information as individually identifiable health information held or sent by a covered entity or business associate. It can be electronic, paper, or oral.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: 'Which groups are covered entities under the HIPAA Privacy Rule?',
				d: 'Health plans, clearinghouses, and e-billing providers',
				c: 2,
				w: [
					'Gyms, schools, and employers that keep wellness records',
					'Pharmaceutical companies and medical device makers',
					'Life insurance companies and car insurance companies'
				],
				qd: 'Health plans, clearinghouses, and e-billing providers',
				qw: [
					'Gyms, schools, and employers that keep wellness records',
					'Pharmaceutical companies and medical device makers',
					'Life insurance companies and car insurance companies'
				],
				e: 'HHS lists health plans, health care clearinghouses, and providers who transmit health information electronically as covered entities. Their business associates must also protect PHI.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: 'Which federal office enforces the HIPAA Privacy Rule?',
				d: 'The HHS Office for Civil Rights',
				c: 2,
				w: [
					'The Food and Drug Administration',
					'The Occupational Safety and Health Administration',
					'The Centers for Disease Control and Prevention'
				],
				qd: 'The HHS Office for Civil Rights',
				qw: [
					'The Food and Drug Administration',
					'The Occupational Safety and Health Administration',
					'The Centers for Disease Control and Prevention'
				],
				e: 'HHS explains that its Office for Civil Rights is responsible for enforcing the Privacy Rule. Criminal cases are referred to the Department of Justice.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: "For which purposes may PHI be used without the patient's written authorization?",
				d: 'Treatment, payment, and health care operations',
				c: 2,
				w: [
					'Marketing new products to the patient',
					'Selling the information to outside research firms',
					'Posting success stories online'
				],
				qd: 'Treatment, payment, and health care operations',
				qw: [
					'Marketing new products to the patient',
					'Selling the information to outside research firms',
					'Posting success stories online'
				],
				e: 'The Privacy Rule permits use and disclosure of PHI for treatment, payment, and health care operations. Most other uses, such as marketing, require written authorization.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: 'Under the minimum necessary standard, how much PHI should staff share?',
				d: 'Sharing just the PHI needed for the task',
				c: 2,
				w: [
					'Keeping records for at least one year',
					'Charging the lowest fee for record copies',
					'Hiring at least one privacy officer per floor'
				],
				qd: 'Sharing just the PHI needed for the task',
				qw: [
					'Keeping records for at least one year',
					'Charging the lowest fee for record copies',
					'Hiring at least one privacy officer per floor'
				],
				e: 'HHS explains that covered entities must make reasonable efforts to use or disclose the minimum PHI needed. This standard does not apply to disclosures for treatment.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: 'Which document must a covered entity give patients to explain how their PHI is used?',
				d: 'A notice of privacy practices',
				c: 2,
				w: [
					'A signed advance directive form',
					'A durable power of attorney',
					'An incident report'
				],
				qd: 'A notice of privacy practices',
				qw: [
					'A signed advance directive form',
					'A durable power of attorney',
					'An incident report'
				],
				e: 'The Privacy Rule requires covered entities to give a notice of privacy practices. It explains how PHI may be used and what rights patients have.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: 'Which situation is a HIPAA violation by a medical assistant?',
				d: "Discussing a patient's diagnosis with a friend",
				c: 2,
				w: [
					"Sending a lab result to the patient's treating doctor",
					'Calling a pharmacy to confirm a prescription',
					'Giving a patient a copy of their own record'
				],
				qd: "Discussing a patient's diagnosis with a friend",
				qw: [
					"Sending a lab result to the patient's treating doctor",
					'Calling a pharmacy to confirm a prescription',
					'Giving a patient a copy of their own record'
				],
				e: 'Sharing PHI with someone who has no treatment, payment, or operations role is an improper disclosure. The other actions are permitted uses of PHI.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: 'What is the maximum HIPAA criminal penalty for knowingly obtaining or disclosing PHI?',
				d: '$50,000 and up to 1 year in prison',
				c: 2,
				w: [
					'$5,000 and up to 30 days in jail',
					'$1,000,000 and up to 20 years in prison',
					'$500 and a written warning'
				],
				qd: '$50,000 and up to 1 year in prison',
				qw: [
					'$5,000 and up to 30 days in jail',
					'$1,000,000 and up to 20 years in prison',
					'$500 and a written warning'
				],
				e: 'The base tier for knowing violations is a fine of up to $50,000 and up to one year in prison. Penalties rise for false pretenses or intent to sell PHI.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/special-topics/hitech-act-enforcement-interim-final-rule/index.html',
				s: 'HHS: HITECH Act Enforcement Interim Final Rule'
			},
			{
				t: 'What is the maximum criminal penalty for obtaining PHI under false pretenses?',
				d: '$100,000 and up to 5 years in prison',
				c: 2,
				w: [
					'$10,000 and up to 6 months in jail',
					'$2,000,000 and up to 25 years in prison',
					'$250 and community service'
				],
				qd: '$100,000 and up to 5 years in prison',
				qw: [
					'$10,000 and up to 6 months in jail',
					'$2,000,000 and up to 25 years in prison',
					'$250 and community service'
				],
				e: 'Offenses committed under false pretenses carry fines up to $100,000 and up to five years in prison. The highest tier applies to intent to sell or misuse PHI.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/special-topics/hitech-act-enforcement-interim-final-rule/index.html',
				s: 'HHS: HITECH Act Enforcement Interim Final Rule'
			},
			{
				t: 'What is the highest HIPAA criminal penalty for intent to sell PHI for gain?',
				d: '$250,000 and up to 10 years in prison',
				c: 2,
				w: [
					'$25,000 and up to 2 years in prison',
					'$5,000,000 and up to 40 years in prison',
					'$1,000 and a suspended license'
				],
				qd: '$250,000 and up to 10 years in prison',
				qw: [
					'$25,000 and up to 2 years in prison',
					'$5,000,000 and up to 40 years in prison',
					'$1,000 and a suspended license'
				],
				e: 'Intent to sell, transfer, or use PHI for commercial gain, personal gain, or harm carries fines up to $250,000 and up to ten years in prison. It is the top criminal tier.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/special-topics/hitech-act-enforcement-interim-final-rule/index.html',
				s: 'HHS: HITECH Act Enforcement Interim Final Rule'
			},
			{
				t: 'Who are business associates under HIPAA?',
				d: 'Outside firms that handle PHI for a provider',
				c: 2,
				w: [
					'Patients who pay their bills on time',
					'Family members listed as the emergency contacts',
					'Staff who work at the front desk part time'
				],
				qd: 'Outside firms that handle PHI for a provider',
				qw: [
					'Patients who pay their bills on time',
					'Family members listed as the emergency contacts',
					'Staff who work at the front desk part time'
				],
				e: 'HHS describes business associates as persons or companies that perform services involving PHI for a covered entity, such as billing or claims processing. They must sign agreements to protect that PHI.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/privacy/laws-regulations/index.html',
				s: 'HHS: Summary of the HIPAA Privacy Rule'
			},
			{
				t: 'When was the HITECH Act signed into law?',
				d: 'February 17, 2009',
				c: 3,
				w: ['December 1, 1991', 'September 1, 2007', 'May 21, 2008'],
				qd: 'February 17, 2009',
				qw: ['December 1, 1991', 'September 1, 2007', 'May 21, 2008'],
				e: 'HITECH was enacted on February 17, 2009 as part of the American Recovery and Reinvestment Act. It strengthened HIPAA enforcement.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/special-topics/hitech-act-enforcement-interim-final-rule/index.html',
				s: 'HHS: HITECH Act Enforcement Interim Final Rule'
			},
			{
				t: 'What is one main purpose of the HITECH Act?',
				d: 'To promote EHRs and strengthen HIPAA enforcement',
				c: 3,
				w: [
					'To set the federal minimum wage for health care workers',
					'To require advance directives for every patient',
					'To license medical assistants in every state'
				],
				qd: 'To promote EHRs and strengthen HIPAA enforcement',
				qw: [
					'To set the federal minimum wage for health care workers',
					'To require advance directives for every patient',
					'To license medical assistants in every state'
				],
				e: 'HITECH promotes the adoption of health information technology and strengthens HIPAA privacy and security enforcement. It also added breach notification duties.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/special-topics/hitech-act-enforcement-interim-final-rule/index.html',
				s: 'HHS: HITECH Act Enforcement Interim Final Rule'
			},
			{
				t: 'Which law makes covered entities notify patients after a breach of unsecured PHI?',
				d: 'The HITECH Act of 2009',
				c: 3,
				w: [
					'The Patient Self-Determination Act',
					'The Good Samaritan law',
					'The Controlled Substances Act'
				],
				qd: 'The HITECH Act of 2009',
				qw: [
					'The Patient Self-Determination Act',
					'The Good Samaritan law',
					'The Controlled Substances Act'
				],
				e: 'HITECH created the requirement to notify affected individuals when unsecured PHI is breached. It also increased civil penalties for HIPAA violations.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/special-topics/hitech-act-enforcement-interim-final-rule/index.html',
				s: 'HHS: HITECH Act Enforcement Interim Final Rule'
			},
			{
				t: 'What does GINA protect people from?',
				d: 'Genetic bias in health coverage and hiring',
				c: 3,
				w: [
					'Losing access to their own medical records later',
					'Being charged for emergency care',
					'Having to sign an advance directive'
				],
				qd: 'Genetic bias in health coverage and hiring',
				qw: [
					'Losing access to their own medical records later',
					'Being charged for emergency care',
					'Having to sign an advance directive'
				],
				e: 'HHS explains that GINA bars health plans and employers from discriminating based on genetic information. It was signed on May 21, 2008.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/special-topics/genetic-information/index.html',
				s: 'HHS: Genetic Information (GINA)'
			},
			{
				t: 'When was the Genetic Information Nondiscrimination Act (GINA) signed?',
				d: 'May 21, 2008',
				c: 3,
				w: ['February 17, 2009', 'December 1, 1991', 'July 1, 1973'],
				qd: 'May 21, 2008',
				qw: ['February 17, 2009', 'December 1, 1991', 'July 1, 1973'],
				e: 'GINA was signed into law on May 21, 2008. It covers genetic discrimination in health coverage and employment.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/special-topics/genetic-information/index.html',
				s: 'HHS: Genetic Information (GINA)'
			},
			{
				t: 'Which use of genetic information does GINA bar a health plan from making?',
				d: 'Using it to set premiums or eligibility',
				c: 3,
				w: [
					"Using it to schedule a patient's next visit",
					'Using it to mail a privacy notice',
					'Using it to update a phone number'
				],
				qd: 'Using it to set premiums or eligibility',
				qw: [
					"Using it to schedule a patient's next visit",
					'Using it to mail a privacy notice',
					'Using it to update a phone number'
				],
				e: 'Under GINA, group health plans and insurers may not use genetic information to set premiums or decide eligibility. HHS also treats genetic information as PHI under HIPAA.',
				u: 'https://www.hhs.gov/hipaa/for-professionals/special-topics/genetic-information/index.html',
				s: 'HHS: Genetic Information (GINA)'
			}
		]
	},
	{
		slug: 'ccma-legal-concepts-consent-study',
		cert: 'ccma',
		title: 'Legal Concepts & Consent Study Guide (Handout)',
		label: 'CMA: Legal Concepts & Consent (Handout)',
		lede: 'Torts, negligence and the four Ds, consent types, Good Samaritan laws, reporting duties, and abandonment.',
		categories: [
			'Torts and negligence',
			'Malpractice and the four Ds',
			'Consent',
			'Reporting, Good Samaritan, and ending care'
		],
		cards: [
			{
				t: 'What is a tort?',
				d: 'A civil wrong that causes harm to another person',
				c: 0,
				w: [
					'A crime that is punished by a long time in prison',
					'A contract signed by a patient and a provider',
					'A license issued by a state medical board'
				],
				qd: 'A civil wrong that causes harm to another person',
				qw: [
					'A crime that is punished by a long time in prison',
					'A contract signed by a patient and a provider',
					'A license issued by a state medical board'
				],
				e: 'StatPearls defines a tort as a civil wrong that causes harm and gives the injured person a right to sue. Negligence and battery are common torts in health care.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK441953/',
				s: 'NCBI Bookshelf (StatPearls): Tort'
			},
			{
				t: 'What is the difference between an intentional and an unintentional tort?',
				d: 'Whether the person meant to perform the act',
				c: 0,
				w: [
					'Whether the patient paid for the care given',
					'Whether the act happened during work hours',
					'Whether a police officer saw the act happen'
				],
				qd: 'Whether the person meant to perform the act',
				qw: [
					'Whether the patient paid for the care given',
					'Whether the act happened during work hours',
					'Whether a police officer saw the act happen'
				],
				e: 'Intentional torts, such as battery, involve a deliberate act. Unintentional torts, such as negligence, come from carelessness rather than intent.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK441953/',
				s: 'NCBI Bookshelf (StatPearls): Tort'
			},
			{
				t: 'Which tort describes touching a patient without consent?',
				d: 'Battery',
				c: 0,
				w: ['Assault', 'Libel', 'Slander'],
				qd: 'Battery',
				qw: ['Assault', 'Libel', 'Slander'],
				e: 'Battery is harmful or offensive contact without consent, such as giving an injection a patient refused. Assault is the threat of such contact.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK441953/',
				s: 'NCBI Bookshelf (StatPearls): Tort'
			},
			{
				t: 'Which tort describes a threat that makes a patient fear harmful contact?',
				d: 'Assault',
				c: 0,
				w: ['Battery', 'Defamation', 'Negligence'],
				qd: 'Assault',
				qw: ['Battery', 'Defamation', 'Negligence'],
				e: 'Assault is an act or threat that makes a person reasonably fear harmful or offensive contact. Battery is the actual contact.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK441953/',
				s: 'NCBI Bookshelf (StatPearls): Tort'
			},
			{
				t: 'What is defamation that is written down called?',
				d: 'Libel',
				c: 0,
				w: ['Slander', 'Assault', 'Fraud'],
				qd: 'Libel',
				qw: ['Slander', 'Assault', 'Fraud'],
				e: "Defamation is a false statement that harms someone's reputation. Written defamation is libel and spoken defamation is slander.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK441953/',
				s: 'NCBI Bookshelf (StatPearls): Tort'
			},
			{
				t: 'Which tort describes keeping a patient from leaving without legal reason?',
				d: 'False imprisonment',
				c: 0,
				w: ['Invasion of privacy', 'Breach of contract', 'Abandonment'],
				qd: 'False imprisonment',
				qw: ['Invasion of privacy', 'Breach of contract', 'Abandonment'],
				e: 'False imprisonment is restraining a person or stopping them from leaving without legal authority. Unneeded restraints can be an example.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK441953/',
				s: 'NCBI Bookshelf (StatPearls): Tort'
			},
			{
				t: 'What is negligence?',
				d: 'Failing to act as a reasonable person would',
				c: 0,
				w: [
					'Harming someone on purpose with a weapon or tool',
					'Refusing to sign a consent form',
					'Telling a patient bad news in public'
				],
				qd: 'Failing to act as a reasonable person would',
				qw: [
					'Harming someone on purpose with a weapon or tool',
					'Refusing to sign a consent form',
					'Telling a patient bad news in public'
				],
				e: 'Negligence is an unintentional tort in which a person fails to use the care a reasonable person would use. Malpractice is negligence by a professional.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470573/',
				s: 'NCBI Bookshelf (StatPearls): Medical Malpractice'
			},
			{
				t: "Which tort describes spoken false statements that harm a person's reputation?",
				d: 'Slander',
				c: 0,
				w: ['Libel', 'Battery', 'Assault'],
				qd: 'Slander',
				qw: ['Libel', 'Battery', 'Assault'],
				e: 'Defamation can be written or spoken. StatPearls explains that spoken defamation is slander, while written defamation is libel.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK441953/',
				s: 'NCBI Bookshelf (StatPearls): Tort'
			},
			{
				t: 'What is medical malpractice?',
				d: 'Professional negligence that injures a patient',
				c: 1,
				w: [
					'A billing error that charges too little',
					"A patient's refusal to follow the medical advice given",
					'A late arrival to a scheduled appointment'
				],
				qd: 'Professional negligence that injures a patient',
				qw: [
					'A billing error that charges too little',
					"A patient's refusal to follow the medical advice given",
					'A late arrival to a scheduled appointment'
				],
				e: "StatPearls describes malpractice as a provider's failure to meet the standard of care, causing injury. It is a form of professional negligence.",
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470573/',
				s: 'NCBI Bookshelf (StatPearls): Medical Malpractice'
			},
			{
				t: 'Which four elements must be proven in a malpractice claim?',
				d: 'Duty, dereliction, direct cause, and damages',
				c: 1,
				w: [
					'Diagnosis, dosage, delivery, and discharge plans',
					'Danger, delay, defense, and documentation',
					'Deposition, discovery, decision, and debt'
				],
				qd: 'Duty, dereliction, direct cause, and damages',
				qw: [
					'Diagnosis, dosage, delivery, and discharge plans',
					'Danger, delay, defense, and documentation',
					'Deposition, discovery, decision, and debt'
				],
				e: 'StatPearls lists the elements of malpractice as duty, breach of duty, causation, and damages. They are often taught as the four Ds.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470573/',
				s: 'NCBI Bookshelf (StatPearls): Medical Malpractice'
			},
			{
				t: 'In the four Ds of negligence, what does duty mean?',
				d: 'A care relationship existed between provider and patient',
				c: 1,
				w: [
					'The provider worked a full shift on the day the care was given',
					'The patient paid a copay before being seen',
					'The office posted its hours on the door'
				],
				qd: 'A care relationship existed between provider and patient',
				qw: [
					'The provider worked a full shift on the day the care was given',
					'The patient paid a copay before being seen',
					'The office posted its hours on the door'
				],
				e: 'Duty arises when a provider and patient relationship exists, creating an obligation to provide care. Without duty, there is no malpractice claim.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470573/',
				s: 'NCBI Bookshelf (StatPearls): Medical Malpractice'
			},
			{
				t: 'In the four Ds of negligence, what does dereliction mean?',
				d: 'The provider failed to meet the standard of care',
				c: 1,
				w: [
					'The patient missed a follow up appointment last month',
					'The clinic closed earlier than usual that day',
					'The patient chose a different provider later'
				],
				qd: 'The provider failed to meet the standard of care',
				qw: [
					'The patient missed a follow up appointment last month',
					'The clinic closed earlier than usual that day',
					'The patient chose a different provider later'
				],
				e: 'Dereliction, or breach of duty, means the provider did not act as a reasonably careful provider would. Expert witnesses often describe the expected standard.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470573/',
				s: 'NCBI Bookshelf (StatPearls): Medical Malpractice'
			},
			{
				t: 'In the four Ds of negligence, what does direct cause mean?',
				d: "The breach directly led to the patient's injury",
				c: 1,
				w: [
					'The provider directly billed the insurance company',
					'The patient directly asked for the procedure',
					'The injury happened directly in the clinic'
				],
				qd: "The breach directly led to the patient's injury",
				qw: [
					'The provider directly billed the insurance company',
					'The patient directly asked for the procedure',
					'The injury happened directly in the clinic'
				],
				e: 'Direct cause, or causation, links the breach to the harm. If the injury would have happened anyway, the claim usually fails.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470573/',
				s: 'NCBI Bookshelf (StatPearls): Medical Malpractice'
			},
			{
				t: 'In the four Ds of negligence, what does damages mean?',
				d: 'The patient suffered real harm or loss',
				c: 1,
				w: [
					"The clinic's equipment was broken",
					"The provider's car was in a minor accident",
					'The medical chart was torn or lost'
				],
				qd: 'The patient suffered real harm or loss',
				qw: [
					"The clinic's equipment was broken",
					"The provider's car was in a minor accident",
					'The medical chart was torn or lost'
				],
				e: 'Damages are the actual injury, pain, or financial loss the patient suffered. A breach that causes no harm does not support a malpractice award.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470573/',
				s: 'NCBI Bookshelf (StatPearls): Medical Malpractice'
			},
			{
				t: 'What does the doctrine of res ipsa loquitur mean?',
				d: 'The thing speaks for itself',
				c: 1,
				w: [
					'Let the buyer beware',
					'Let the master answer',
					'Do no harm to the patient first'
				],
				qd: 'The thing speaks for itself',
				qw: [
					'Let the buyer beware',
					'Let the master answer',
					'Do no harm to the patient first'
				],
				e: 'Res ipsa loquitur is Latin for the thing speaks for itself. It applies when an injury would not normally happen without negligence, such as a sponge left inside a patient.',
				u: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC1276519/',
				s: 'PubMed Central (Baylor University Medical Center Proceedings): Res Ipsa Loquitur'
			},
			{
				t: 'What is the role of an expert witness in a malpractice case?',
				d: 'To explain the standard of care to the court',
				c: 1,
				w: [
					'To decide the verdict and set the damages owed',
					'To represent the patient as their lawyer',
					'To serve as the judge in the hearing'
				],
				qd: 'To explain the standard of care to the court',
				qw: [
					'To decide the verdict and set the damages owed',
					'To represent the patient as their lawyer',
					'To serve as the judge in the hearing'
				],
				e: 'StatPearls describes expert witnesses as professionals who help the court understand the standard of care and whether it was met. They do not decide the case.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK436001/',
				s: 'NCBI Bookshelf (StatPearls): Expert Witness'
			},
			{
				t: 'What does informed consent require a patient to understand?',
				d: 'The procedure, its risks, benefits, and alternatives',
				c: 2,
				w: [
					"The provider's education and full employment history",
					"The cost of every other patient's care that day",
					'The names of the staff who clean the room'
				],
				qd: 'The procedure, its risks, benefits, and alternatives',
				qw: [
					"The provider's education and full employment history",
					"The cost of every other patient's care that day",
					'The names of the staff who clean the room'
				],
				e: 'StatPearls lists the nature of the procedure, risks, benefits, and alternatives, including no treatment, as elements of informed consent. The patient must also have capacity.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK430827/',
				s: 'NCBI Bookshelf (StatPearls): Informed Consent'
			},
			{
				t: 'A patient rolls up a sleeve and holds out an arm for a blood draw. What type of consent is this?',
				d: 'Implied consent',
				c: 2,
				w: ['Express written consent', 'Emergency consent', 'Proxy consent'],
				qd: 'Implied consent',
				qw: ['Express written consent', 'Emergency consent', 'Proxy consent'],
				e: "Implied consent is shown by a patient's actions rather than words. Holding out an arm for a blood draw is a classic example.",
				u: 'https://www.ihs.gov/riskmanagement/manual/manualsection04/',
				s: 'IHS Risk Management Manual: Informed Consent'
			},
			{
				t: 'Which type of consent is given out loud or in writing?',
				d: 'Express consent',
				c: 2,
				w: ['Implied consent', 'Presumed consent', 'Assumed consent'],
				qd: 'Express consent',
				qw: ['Implied consent', 'Presumed consent', 'Assumed consent'],
				e: 'Express consent is stated directly, either verbally or in writing. Written express consent is usually required for surgery and invasive procedures.',
				u: 'https://www.ihs.gov/riskmanagement/manual/manualsection04/',
				s: 'IHS Risk Management Manual: Informed Consent'
			},
			{
				t: 'When may care be given without consent from an unconscious patient?',
				d: 'In an emergency when delay would cause harm',
				c: 2,
				w: [
					'Whenever the provider is running late for a visit',
					'When the patient has unpaid bills',
					'When a family friend gives permission'
				],
				qd: 'In an emergency when delay would cause harm',
				qw: [
					'Whenever the provider is running late for a visit',
					'When the patient has unpaid bills',
					'When a family friend gives permission'
				],
				e: 'StatPearls notes that in an emergency, consent is presumed when the patient cannot respond and waiting would cause serious harm. This is the emergency exception.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK430827/',
				s: 'NCBI Bookshelf (StatPearls): Informed Consent'
			},
			{
				t: 'What must a patient have in order to give valid informed consent?',
				d: 'The capacity to understand and decide',
				c: 2,
				w: [
					'A family member present in the exam room',
					'A paid balance on their account',
					'A referral from another provider'
				],
				qd: 'The capacity to understand and decide',
				qw: [
					'A family member present in the exam room',
					'A paid balance on their account',
					'A referral from another provider'
				],
				e: 'Valid consent requires decision making capacity and a voluntary choice. A patient who lacks capacity needs a legally authorized surrogate.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK430827/',
				s: 'NCBI Bookshelf (StatPearls): Informed Consent'
			},
			{
				t: 'Who usually gives consent for medical care of a minor?',
				d: 'A parent or legal guardian',
				c: 2,
				w: [
					"The minor's teacher or coach",
					'Whichever adult brings the child in',
					'The medical assistant on duty'
				],
				qd: 'A parent or legal guardian',
				qw: [
					"The minor's teacher or coach",
					'Whichever adult brings the child in',
					'The medical assistant on duty'
				],
				e: 'Minors usually cannot give legal consent, so a parent or guardian consents for them. State laws allow some exceptions, such as emancipated minors.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK430827/',
				s: 'NCBI Bookshelf (StatPearls): Informed Consent'
			},
			{
				t: "What is the medical assistant's usual role in obtaining informed consent?",
				d: 'Witnessing the signature after the provider explains',
				c: 2,
				w: [
					'Explaining all of the risks of the procedure by themselves',
					'Signing the form on behalf of the patient',
					'Deciding whether the patient has capacity'
				],
				qd: 'Witnessing the signature after the provider explains',
				qw: [
					'Explaining all of the risks of the procedure by themselves',
					'Signing the form on behalf of the patient',
					'Deciding whether the patient has capacity'
				],
				e: 'StatPearls places the duty to explain a procedure on the clinician who performs it. A medical assistant may witness the signature but does not explain the risks or judge capacity.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK430827/',
				s: 'NCBI Bookshelf (StatPearls): Informed Consent'
			},
			{
				t: 'Who is shielded from liability by Good Samaritan laws?',
				d: 'People who give reasonable emergency help in good faith',
				c: 3,
				w: [
					'Providers who charge a fee for giving roadside emergency care',
					'Anyone who refuses to help at an accident scene',
					'Clinics that treat patients without a license'
				],
				qd: 'People who give reasonable emergency help in good faith',
				qw: [
					'Providers who charge a fee for giving roadside emergency care',
					'Anyone who refuses to help at an accident scene',
					'Clinics that treat patients without a license'
				],
				e: 'StatPearls explains that Good Samaritan laws protect people who give emergency aid in good faith and without pay. They do not cover gross negligence.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK542176/',
				s: 'NCBI Bookshelf (StatPearls): Good Samaritan Laws'
			},
			{
				t: 'When does Good Samaritan protection usually not apply?',
				d: 'When the rescuer acts with gross negligence',
				c: 3,
				w: [
					'When the rescuer stops to help a stranger nearby',
					'When the rescuer calls 911 first',
					'When the rescuer stays until help arrives'
				],
				qd: 'When the rescuer acts with gross negligence',
				qw: [
					'When the rescuer stops to help a stranger nearby',
					'When the rescuer calls 911 first',
					'When the rescuer stays until help arrives'
				],
				e: 'Good Samaritan laws cover reasonable care given in good faith. Gross negligence, reckless conduct, or expecting payment can remove the protection.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK542176/',
				s: 'NCBI Bookshelf (StatPearls): Good Samaritan Laws'
			},
			{
				t: 'Which situation must a health care worker report to authorities?',
				d: 'Suspected child abuse',
				c: 3,
				w: [
					"A patient's favorite food",
					'A late insurance payment',
					'A canceled appointment'
				],
				qd: 'Suspected child abuse',
				qw: [
					"A patient's favorite food",
					'A late insurance payment',
					'A canceled appointment'
				],
				e: 'Mandatory reporting laws require health care workers to report suspected child abuse. Most states also require reporting suspected elder abuse.',
				u: 'https://pubmed.ncbi.nlm.nih.gov/32809525/',
				s: 'PubMed (StatPearls): Mandatory Reporting Laws'
			},
			{
				t: 'Besides abuse, what else must often be reported to public health agencies?',
				d: 'Certain communicable diseases',
				c: 3,
				w: [
					'Every prescription written that day',
					'Patients who miss two appointments',
					"Changes in a patient's home address"
				],
				qd: 'Certain communicable diseases',
				qw: [
					'Every prescription written that day',
					'Patients who miss two appointments',
					"Changes in a patient's home address"
				],
				e: 'StatPearls notes that certain infectious diseases must be reported to public health authorities. Reporting helps track and control outbreaks.',
				u: 'https://pubmed.ncbi.nlm.nih.gov/32809525/',
				s: 'PubMed (StatPearls): Mandatory Reporting Laws'
			},
			{
				t: 'What is patient abandonment?',
				d: 'Ending care without notice while care is still needed',
				c: 3,
				w: [
					'Referring a patient to an outside specialist for more testing',
					'Closing the office on a scheduled holiday',
					'Asking a patient to wait in the lobby'
				],
				qd: 'Ending care without notice while care is still needed',
				qw: [
					'Referring a patient to an outside specialist for more testing',
					'Closing the office on a scheduled holiday',
					'Asking a patient to wait in the lobby'
				],
				e: 'The AMA says a physician may end a relationship but must give notice and help arrange other care. Leaving a patient who still needs care without notice is abandonment.',
				u: 'https://code-medical-ethics.ama-assn.org/ethics-opinions/terminating-patient-physician-relationship',
				s: 'AMA Code of Medical Ethics: Opinion 1.1.5, Terminating a Patient-Physician Relationship'
			},
			{
				t: 'What should a physician do before ending care with a patient?',
				d: 'Give notice so the patient can find a new doctor',
				c: 3,
				w: [
					'Stop all care and appointments on the very same day',
					"Tell the patient's employer about the decision",
					"Delete the patient's medical records"
				],
				qd: 'Give notice so the patient can find a new doctor',
				qw: [
					'Stop all care and appointments on the very same day',
					"Tell the patient's employer about the decision",
					"Delete the patient's medical records"
				],
				e: 'The AMA Code of Medical Ethics advises giving enough notice for the patient to secure another physician. The physician should also help transfer care and records.',
				u: 'https://code-medical-ethics.ama-assn.org/ethics-opinions/terminating-patient-physician-relationship',
				s: 'AMA Code of Medical Ethics: Opinion 1.1.5, Terminating a Patient-Physician Relationship'
			},
			{
				t: 'How should a physician help a patient after ending the relationship?',
				d: 'Help transfer records and care to the new provider',
				c: 3,
				w: [
					'Refuse to send the records unless the bill is paid in full',
					"Call the patient's family to explain the reason",
					'Keep treating the patient with no end date'
				],
				qd: 'Help transfer records and care to the new provider',
				qw: [
					'Refuse to send the records unless the bill is paid in full',
					"Call the patient's family to explain the reason",
					'Keep treating the patient with no end date'
				],
				e: 'AMA Opinion 1.1.5 says physicians should facilitate transfer of care, including records, when ending a relationship. This protects continuity of care.',
				u: 'https://code-medical-ethics.ama-assn.org/ethics-opinions/terminating-patient-physician-relationship',
				s: 'AMA Code of Medical Ethics: Opinion 1.1.5, Terminating a Patient-Physician Relationship'
			}
		]
	},
	{
		slug: 'ccma-infection-mental-health-study',
		cert: 'ccma',
		title: 'Infection Control, Mental Health & End-of-Life Care Study Guide (Handout)',
		label: 'CMA: Infection Control, Mental Health & End of Life (Handout)',
		lede: 'Standard and transmission precautions, key infections, delirium vs dementia, hospice, and dying.',
		categories: [
			'Standard precautions',
			'Transmission precautions and infections',
			'Disinfection and sterilization',
			'Mental health and cognition',
			'End-of-life care'
		],
		cards: [
			{
				t: 'When are standard precautions used?',
				d: 'With every patient, infected or not',
				c: 0,
				w: [
					'With patients who have a confirmed infection',
					'With patients who look visibly sick that day',
					'With patients older than 65 years of age'
				],
				qd: 'With every patient, infected or not',
				qw: [
					'With patients who have a confirmed infection',
					'With patients who look visibly sick that day',
					'With patients older than 65 years of age'
				],
				e: 'CDC describes standard precautions as the minimum practices for all patient care, regardless of suspected or confirmed infection. They protect both staff and patients.',
				u: 'https://www.cdc.gov/infection-control/hcp/basics/standard-precautions.html',
				s: 'CDC: Standard Precautions for All Patient Care'
			},
			{
				t: 'What is the single most important way to prevent the spread of infection?',
				d: 'Hand hygiene',
				c: 0,
				w: ['Wearing a hair net', 'Taking vitamin C daily', 'Opening a window'],
				qd: 'Hand hygiene',
				qw: ['Wearing a hair net', 'Taking vitamin C daily', 'Opening a window'],
				e: 'CDC lists hand hygiene first among standard precautions. Clean hands before and after patient contact and after removing gloves.',
				u: 'https://www.cdc.gov/infection-control/hcp/basics/standard-precautions.html',
				s: 'CDC: Standard Precautions for All Patient Care'
			},
			{
				t: 'When should a medical assistant perform hand hygiene?',
				d: 'Before and after patient contact and after removing gloves',
				c: 0,
				w: [
					'At the start of the shift and again at the end of the shift',
					'After lunch breaks and after phone calls to the pharmacy',
					"Before charting and after filing the morning's paperwork"
				],
				qd: 'Before and after patient contact and after removing gloves',
				qw: [
					'At the start of the shift and again at the end of the shift',
					'After lunch breaks and after phone calls to the pharmacy',
					"Before charting and after filing the morning's paperwork"
				],
				e: 'CDC recommends hand hygiene before touching a patient, after contact, and after removing gloves. Gloves do not replace hand hygiene.',
				u: 'https://www.cdc.gov/infection-control/hcp/basics/standard-precautions.html',
				s: 'CDC: Standard Precautions for All Patient Care'
			},
			{
				t: 'What do universal precautions direct workers to do?',
				d: 'Treat all blood as potentially infectious',
				c: 0,
				w: [
					'Test every patient for HIV before care',
					'Wear a gown for every patient encounter',
					'Use gloves solely for patients with hepatitis'
				],
				qd: 'Treat all blood as potentially infectious',
				qw: [
					'Test every patient for HIV before care',
					'Wear a gown for every patient encounter',
					'Use gloves solely for patients with hepatitis'
				],
				e: 'StatPearls explains that universal precautions treat all blood and certain body fluids as if they carry bloodborne pathogens. They were later folded into standard precautions.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK470223/',
				s: 'NCBI Bookshelf (StatPearls): Universal Precautions'
			},
			{
				t: 'Which OSHA standard protects workers from exposure to blood and other infectious materials?',
				d: 'The Bloodborne Pathogens rule',
				c: 0,
				w: [
					'The Hazard Communication rule',
					'The Walking-Working Surfaces rule',
					'The Occupational Noise Exposure rule'
				],
				qd: 'The Bloodborne Pathogens rule',
				qw: [
					'The Hazard Communication rule',
					'The Walking-Working Surfaces rule',
					'The Occupational Noise Exposure rule'
				],
				e: "OSHA's Bloodborne Pathogens standard requires employers to protect workers exposed to blood and other potentially infectious materials. It covers PPE, training, and hepatitis B vaccination.",
				u: 'https://www.osha.gov/bloodborne-pathogens/general',
				s: 'OSHA: Bloodborne Pathogens, General'
			},
			{
				t: 'How should used needles and other sharps be handled?',
				d: 'Placed right away in a sharps container',
				c: 0,
				w: [
					'Recapped with two hands and placed in the regular trash',
					'Bent or broken before they are thrown away',
					'Left on the tray for housekeeping to collect'
				],
				qd: 'Placed right away in a sharps container',
				qw: [
					'Recapped with two hands and placed in the regular trash',
					'Bent or broken before they are thrown away',
					'Left on the tray for housekeeping to collect'
				],
				e: 'CDC lists safe handling of sharps under standard precautions. Used sharps go straight into a puncture resistant container to prevent needlestick injuries.',
				u: 'https://www.cdc.gov/infection-control/hcp/basics/standard-precautions.html',
				s: 'CDC: Standard Precautions for All Patient Care'
			},
			{
				t: 'What should be done with gloves after caring for one patient?',
				d: 'Remove them and clean hands before the next patient',
				c: 0,
				w: [
					'Wash the gloves and reuse them for the next patient',
					'Keep them on for the rest of the shift',
					'Wipe them with alcohol and keep going'
				],
				qd: 'Remove them and clean hands before the next patient',
				qw: [
					'Wash the gloves and reuse them for the next patient',
					'Keep them on for the rest of the shift',
					'Wipe them with alcohol and keep going'
				],
				e: 'CDC directs staff to remove gloves after each patient and perform hand hygiene. Gloves can have tiny holes, and hands can become contaminated during removal.',
				u: 'https://www.cdc.gov/infection-control/hcp/basics/standard-precautions.html',
				s: 'CDC: Standard Precautions for All Patient Care'
			},
			{
				t: 'Which type of precautions requires a gown and gloves for every room entry?',
				d: 'Contact precautions',
				c: 1,
				w: ['Droplet precautions', 'Airborne precautions', 'Reverse precautions'],
				qd: 'Contact precautions',
				qw: ['Droplet precautions', 'Airborne precautions', 'Reverse precautions'],
				e: 'CDC uses contact precautions for organisms spread by touching the patient or surfaces, such as MRSA and C. diff. Staff wear a gown and gloves.',
				u: 'https://www.cdc.gov/infection-control/hcp/isolation-precautions/index.html',
				s: 'CDC: Isolation Precautions Guideline'
			},
			{
				t: 'Which precautions require an airborne infection isolation room and a fit-tested respirator?',
				d: 'Airborne precautions',
				c: 1,
				w: ['Contact precautions', 'Droplet precautions', 'Standard precautions'],
				qd: 'Airborne precautions',
				qw: ['Contact precautions', 'Droplet precautions', 'Standard precautions'],
				e: 'CDC uses airborne precautions for organisms that stay suspended in the air, such as TB. Patients are placed in an airborne infection isolation room.',
				u: 'https://www.cdc.gov/infection-control/hcp/isolation-precautions/index.html',
				s: 'CDC: Isolation Precautions Guideline'
			},
			{
				t: 'Which precautions call for a mask when working close to the patient?',
				d: 'Droplet precautions',
				c: 1,
				w: ['Contact precautions', 'Airborne precautions', 'Protective precautions'],
				qd: 'Droplet precautions',
				qw: ['Contact precautions', 'Airborne precautions', 'Protective precautions'],
				e: 'Droplet precautions apply to infections spread by large respiratory droplets that travel a short distance. CDC calls for a mask when in close contact.',
				u: 'https://www.cdc.gov/infection-control/hcp/isolation-precautions/index.html',
				s: 'CDC: Isolation Precautions Guideline'
			},
			{
				t: 'How is tuberculosis spread?',
				d: 'Through the air when someone with active TB coughs',
				c: 1,
				w: [
					'Through sharing food and drinks at the same dinner table',
					'Through touching doorknobs and countertops',
					'Through mosquito bites in warm climates'
				],
				qd: 'Through the air when someone with active TB coughs',
				qw: [
					'Through sharing food and drinks at the same dinner table',
					'Through touching doorknobs and countertops',
					'Through mosquito bites in warm climates'
				],
				e: 'CDC explains that TB germs spread through the air when a person with active TB disease coughs, speaks, or sings. It is not spread by sharing dishes or touching surfaces.',
				u: 'https://www.cdc.gov/tb/index.html',
				s: 'CDC: Tuberculosis (TB)'
			},
			{
				t: 'What is MRSA?',
				d: 'Staph bacteria resistant to common antibiotics',
				c: 1,
				w: [
					'A virus that causes the common cold',
					'A fungus that grows mostly on the feet',
					'A parasite spread by drinking contaminated water'
				],
				qd: 'Staph bacteria resistant to common antibiotics',
				qw: [
					'A virus that causes the common cold',
					'A fungus that grows mostly on the feet',
					'A parasite spread by drinking contaminated water'
				],
				e: 'MedlinePlus describes MRSA as a staph bacterium that does not respond to many common antibiotics. It spreads by contact with infected skin or contaminated items.',
				u: 'https://medlineplus.gov/mrsa.html',
				s: 'MedlinePlus: MRSA'
			},
			{
				t: 'Why is soap and water preferred over alcohol hand rub after caring for a patient with C. diff?',
				d: 'Alcohol does not kill C. diff spores',
				c: 1,
				w: [
					'Soap and water are less drying',
					'Alcohol rub is too expensive to use often',
					'C. diff is spread through the air'
				],
				qd: 'Alcohol does not kill C. diff spores',
				qw: [
					'Soap and water are less drying',
					'Alcohol rub is too expensive to use often',
					'C. diff is spread through the air'
				],
				e: 'CDC notes that C. diff forms spores that alcohol hand rubs do not kill. Washing with soap and water physically removes the spores from the hands.',
				u: 'https://www.cdc.gov/c-diff/hcp/clinical-guidance/index.html',
				s: 'CDC: Clinical Guidance for C. diff Infection Prevention'
			},
			{
				t: 'How are hepatitis B and hepatitis C mainly spread?',
				d: 'Through contact with infected blood',
				c: 1,
				w: [
					'Through coughing and sneezing',
					'Through eating undercooked meat',
					'Through skin to skin contact like hugs'
				],
				qd: 'Through contact with infected blood',
				qw: [
					'Through coughing and sneezing',
					'Through eating undercooked meat',
					'Through skin to skin contact like hugs'
				],
				e: 'CDC explains that hepatitis B and C spread mainly through contact with infected blood, such as shared needles or needlesticks. A vaccine is available for hepatitis B.',
				u: 'https://www.cdc.gov/hepatitis/index.html',
				s: 'CDC: Viral Hepatitis'
			},
			{
				t: 'Which hepatitis virus spreads mainly through the fecal oral route?',
				d: 'Hepatitis A',
				c: 1,
				w: ['Hepatitis B', 'Hepatitis C', 'Hepatitis D'],
				qd: 'Hepatitis A',
				qw: ['Hepatitis B', 'Hepatitis C', 'Hepatitis D'],
				e: 'CDC describes hepatitis A as spreading mainly through contaminated food or water or close contact. Good hand washing and vaccination help prevent it.',
				u: 'https://www.cdc.gov/hepatitis/index.html',
				s: 'CDC: Viral Hepatitis'
			},
			{
				t: 'Which vaccine must employers offer to workers with occupational exposure to blood?',
				d: 'Hepatitis B vaccine',
				c: 1,
				w: ['Shingles vaccine', 'Chickenpox vaccine', 'Hepatitis A vaccine'],
				qd: 'Hepatitis B vaccine',
				qw: ['Shingles vaccine', 'Chickenpox vaccine', 'Hepatitis A vaccine'],
				e: "OSHA's Bloodborne Pathogens standard requires employers to make the hepatitis B vaccine available to exposed workers at no cost. Hepatitis B is a bloodborne virus.",
				u: 'https://www.osha.gov/bloodborne-pathogens/general',
				s: 'OSHA: Bloodborne Pathogens, General'
			},
			{
				t: 'What does sterilization destroy?',
				d: 'All microbial life, including spores',
				c: 2,
				w: [
					'Most bacteria but not spores',
					'Visible dirt and debris on the surface',
					'Odors left on the instrument'
				],
				qd: 'All microbial life, including spores',
				qw: [
					'Most bacteria but not spores',
					'Visible dirt and debris on the surface',
					'Odors left on the instrument'
				],
				e: 'CDC explains that sterilization destroys all forms of microbial life, including bacterial spores. Disinfection kills many microorganisms but not all spores.',
				u: 'https://www.cdc.gov/infection-control/hcp/disinfection-sterilization/rational-approach.html',
				s: 'CDC: A Rational Approach to Disinfection and Sterilization'
			},
			{
				t: 'Which items must be sterile because they enter sterile tissue or the bloodstream?',
				d: 'Critical items, such as surgical instruments',
				c: 2,
				w: [
					'Noncritical items, such as blood pressure cuffs',
					'Semicritical items, such as thermometers',
					'Household items, such as chairs'
				],
				qd: 'Critical items, such as surgical instruments',
				qw: [
					'Noncritical items, such as blood pressure cuffs',
					'Semicritical items, such as thermometers',
					'Household items, such as chairs'
				],
				e: 'Under the Spaulding system CDC describes, critical items enter sterile tissue or the vascular system and must be sterilized. Semicritical and noncritical items need less.',
				u: 'https://www.cdc.gov/infection-control/hcp/disinfection-sterilization/rational-approach.html',
				s: 'CDC: A Rational Approach to Disinfection and Sterilization'
			},
			{
				t: 'How should a blood pressure cuff that touches only intact skin be treated between patients?',
				d: 'Cleaned with low level disinfection',
				c: 2,
				w: [
					'Sterilized in an autoclave',
					'Thrown away after each use',
					'Soaked in sterile water for a full day'
				],
				qd: 'Cleaned with low level disinfection',
				qw: [
					'Sterilized in an autoclave',
					'Thrown away after each use',
					'Soaked in sterile water for a full day'
				],
				e: 'CDC classifies items that touch only intact skin as noncritical. They need cleaning and low level disinfection rather than sterilization.',
				u: 'https://www.cdc.gov/infection-control/hcp/disinfection-sterilization/rational-approach.html',
				s: 'CDC: A Rational Approach to Disinfection and Sterilization'
			},
			{
				t: 'Which items touch mucous membranes and need at least high level disinfection?',
				d: 'Semicritical items',
				c: 2,
				w: ['Noncritical items', 'Critical items', 'Single-use disposable items'],
				qd: 'Semicritical items',
				qw: ['Noncritical items', 'Critical items', 'Single-use disposable items'],
				e: 'In the Spaulding system, semicritical items contact mucous membranes or nonintact skin. CDC says they require at least high level disinfection.',
				u: 'https://www.cdc.gov/infection-control/hcp/disinfection-sterilization/rational-approach.html',
				s: 'CDC: A Rational Approach to Disinfection and Sterilization'
			},
			{
				t: 'Which condition causes sudden confusion that is often reversible?',
				d: 'Delirium',
				c: 3,
				w: ['Dementia', 'Alzheimer disease', 'Aphasia'],
				qd: 'Delirium',
				qw: ['Dementia', 'Alzheimer disease', 'Aphasia'],
				e: 'MedlinePlus describes delirium as a sudden change in thinking that develops over hours to days. It is often caused by illness, infection, or medicines and can improve when the cause is treated.',
				u: 'https://medlineplus.gov/delirium.html',
				s: 'MedlinePlus: Delirium'
			},
			{
				t: 'How does dementia usually develop?',
				d: 'Gradually, with loss of memory and thinking',
				c: 3,
				w: [
					'Suddenly, over a few hours after surgery',
					'Mainly at night and fully gone by each morning',
					'After a single high fever in childhood'
				],
				qd: 'Gradually, with loss of memory and thinking',
				qw: [
					'Suddenly, over a few hours after surgery',
					'Mainly at night and fully gone by each morning',
					'After a single high fever in childhood'
				],
				e: 'MedlinePlus describes dementia as a gradual loss of brain function that affects memory, thinking, and behavior. It interferes with daily life.',
				u: 'https://medlineplus.gov/ency/article/000739.htm',
				s: 'MedlinePlus: Dementia'
			},
			{
				t: 'What is sundowning?',
				d: 'More confusion late in the afternoon and evening',
				c: 3,
				w: [
					'Sleepiness that follows eating a very large lunch meal',
					'Sunburn that appears late in the day',
					'Early morning waking with no confusion'
				],
				qd: 'More confusion late in the afternoon and evening',
				qw: [
					'Sleepiness that follows eating a very large lunch meal',
					'Sunburn that appears late in the day',
					'Early morning waking with no confusion'
				],
				e: 'NIA describes sundowning as restlessness, agitation, and confusion that can begin or worsen as daylight fades. It is common in people with Alzheimer disease.',
				u: 'https://www.nia.nih.gov/health/alzheimers-changes-behavior-and-communication/coping-agitation-aggression-and-sundowning',
				s: 'NIA: Coping With Agitation, Aggression, and Sundowning'
			},
			{
				t: 'Which approach can help a patient who is sundowning?',
				d: 'Keeping a calm routine and good lighting',
				c: 3,
				w: [
					'Scheduling more visitors late at night',
					'Arguing until the patient agrees',
					'Turning off all lights in the late afternoon'
				],
				qd: 'Keeping a calm routine and good lighting',
				qw: [
					'Scheduling more visitors late at night',
					'Arguing until the patient agrees',
					'Turning off all lights in the late afternoon'
				],
				e: 'NIA suggests a predictable routine, a calm setting, and good lighting in the evening. Reducing noise and clutter can also ease agitation.',
				u: 'https://www.nia.nih.gov/health/alzheimers-changes-behavior-and-communication/coping-agitation-aggression-and-sundowning',
				s: 'NIA: Coping With Agitation, Aggression, and Sundowning'
			},
			{
				t: 'Why should sudden confusion in an older patient be reported right away?',
				d: 'It may be delirium from a new medical problem',
				c: 3,
				w: [
					'It is a normal part of aging and expected',
					'It means the patient is not taking care of themselves',
					'It shows the patient needs a new pair of glasses'
				],
				qd: 'It may be delirium from a new medical problem',
				qw: [
					'It is a normal part of aging and expected',
					'It means the patient is not taking care of themselves',
					'It shows the patient needs a new pair of glasses'
				],
				e: 'MedlinePlus notes delirium is often caused by infection, medicines, or other illness. Prompt reporting lets the provider find and treat the cause.',
				u: 'https://medlineplus.gov/delirium.html',
				s: 'MedlinePlus: Delirium'
			},
			{
				t: 'Who is eligible for hospice care?',
				d: 'People expected to live six months or less',
				c: 4,
				w: [
					'Anyone recovering from minor surgery',
					'Patients newly diagnosed with high blood pressure',
					'Children who need routine vaccines'
				],
				qd: 'People expected to live six months or less',
				qw: [
					'Anyone recovering from minor surgery',
					'Patients newly diagnosed with high blood pressure',
					'Children who need routine vaccines'
				],
				e: 'NIA explains that hospice is for people whose doctor expects them to live six months or less if the illness runs its usual course. The focus is comfort rather than cure.',
				u: 'https://www.nia.nih.gov/health/hospice-and-palliative-care/what-are-palliative-care-and-hospice-care',
				s: 'NIA: What Are Palliative Care and Hospice Care?'
			},
			{
				t: 'How does palliative care differ from hospice care?',
				d: 'It can start at any stage, alongside treatment',
				c: 4,
				w: [
					'It is given in the last 24 hours of life',
					'It requires the patient to stop taking all medicines',
					'It is given in a hospital intensive care unit'
				],
				qd: 'It can start at any stage, alongside treatment',
				qw: [
					'It is given in the last 24 hours of life',
					'It requires the patient to stop taking all medicines',
					'It is given in a hospital intensive care unit'
				],
				e: 'NIA explains that palliative care can begin at diagnosis and continue with curative treatment. Hospice is for people who have stopped treatment to cure the illness.',
				u: 'https://www.nia.nih.gov/health/hospice-and-palliative-care/what-are-palliative-care-and-hospice-care',
				s: 'NIA: What Are Palliative Care and Hospice Care?'
			},
			{
				t: 'What is the main goal of hospice care?',
				d: 'Comfort and quality of life',
				c: 4,
				w: [
					'Curing the illness quickly',
					'Testing new experimental drugs',
					'Moving the patient to surgery'
				],
				qd: 'Comfort and quality of life',
				qw: [
					'Curing the illness quickly',
					'Testing new experimental drugs',
					'Moving the patient to surgery'
				],
				e: 'NCI describes hospice as care that focuses on comfort and quality of life rather than cure. It also supports family members.',
				u: 'https://www.cancer.gov/about-cancer/advanced-cancer/planning/hospice-hp-pdq',
				s: 'NCI: Hospice (PDQ), Health Professional Version'
			},
			{
				t: 'Which breathing pattern shows cycles of deep breaths followed by pauses?',
				d: 'Cheyne-Stokes respirations',
				c: 4,
				w: [
					'Normal quiet breathing',
					'Rapid shallow panting',
					'Pursed lip breathing (COPD)'
				],
				qd: 'Cheyne-Stokes respirations',
				qw: [
					'Normal quiet breathing',
					'Rapid shallow panting',
					'Pursed lip breathing (COPD)'
				],
				e: 'StatPearls describes Cheyne-Stokes respirations as a cycle of gradually deeper and then shallower breaths, followed by a pause. It can appear near death and in heart failure.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK448165/',
				s: 'NCBI Bookshelf (StatPearls): Cheyne-Stokes Respirations'
			},
			{
				t: 'Who does hospice care support besides the patient?',
				d: "The patient's family and caregivers",
				c: 4,
				w: [
					"The patient's employer and coworkers",
					"The patient's insurance company",
					"The patient's neighbors and landlord"
				],
				qd: "The patient's family and caregivers",
				qw: [
					"The patient's employer and coworkers",
					"The patient's insurance company",
					"The patient's neighbors and landlord"
				],
				e: 'NIA notes that hospice teams support family members and caregivers as well as the patient. Support often continues through bereavement.',
				u: 'https://www.nia.nih.gov/health/hospice-and-palliative-care/what-are-palliative-care-and-hospice-care',
				s: 'NIA: What Are Palliative Care and Hospice Care?'
			}
		]
	},
	{
		slug: 'ccma-body-systems-care-study',
		cert: 'ccma',
		title: 'Vital Signs, Body Systems & Personal Care Study Guide (Handout)',
		label: 'CMA: Vital Signs, Body Systems & Personal Care (Handout)',
		lede: 'Vital sign ranges, pulse and blood pressure technique, common conditions, positioning, specimens, and nutrition.',
		categories: [
			'Vital signs',
			'Body systems and common conditions',
			'Positioning and skin care',
			'Specimens, catheters, and nutrition'
		],
		cards: [
			{
				t: 'What is the normal resting pulse range for an adult?',
				d: '60 to 100 beats per minute',
				c: 0,
				w: [
					'40 to 60 beats per minute',
					'100 to 140 beats per minute',
					'20 to 40 beats per minute'
				],
				qd: '60 to 100 beats per minute',
				qw: [
					'40 to 60 beats per minute',
					'100 to 140 beats per minute',
					'20 to 40 beats per minute'
				],
				e: 'MedlinePlus lists a normal resting heart rate of 60 to 100 beats per minute for adults. Well trained athletes may rest at 40 to 60.',
				u: 'https://medlineplus.gov/ency/article/003399.htm',
				s: 'MedlinePlus: Pulse'
			},
			{
				t: 'What is the normal respiratory rate for an adult at rest?',
				d: '12 to 18 breaths per minute',
				c: 0,
				w: [
					'4 to 8 breaths per minute',
					'25 to 35 breaths per minute',
					'40 to 50 breaths per minute'
				],
				qd: '12 to 18 breaths per minute',
				qw: [
					'4 to 8 breaths per minute',
					'25 to 35 breaths per minute',
					'40 to 50 breaths per minute'
				],
				e: 'MedlinePlus lists a normal adult respiratory rate of 12 to 18 breaths per minute at rest. Rates outside this range should be reported.',
				u: 'https://medlineplus.gov/ency/article/002341.htm',
				s: 'MedlinePlus: Vital Signs'
			},
			{
				t: 'What is the average normal adult body temperature?',
				d: '98.6 degrees F (37 degrees C)',
				c: 0,
				w: [
					'96.0 degrees F (35.6 degrees C)',
					'100.4 degrees F (38 degrees C)',
					'101.5 degrees F (38.6 degrees C)'
				],
				qd: '98.6 degrees F (37 degrees C)',
				qw: [
					'96.0 degrees F (35.6 degrees C)',
					'100.4 degrees F (38 degrees C)',
					'101.5 degrees F (38.6 degrees C)'
				],
				e: 'MedlinePlus gives an average normal temperature of 98.6 degrees F, with a normal range of 97.7 to 99.1 degrees F. Temperature varies through the day.',
				u: 'https://medlineplus.gov/ency/article/002341.htm',
				s: 'MedlinePlus: Vital Signs'
			},
			{
				t: 'What blood pressure does MedlinePlus call normal for an adult?',
				d: 'Systolic below 120 and diastolic below 80',
				c: 0,
				w: [
					'Systolic below 160 and diastolic below 100',
					'Systolic above 140 and diastolic above 90',
					'Systolic below 80 and diastolic below 40'
				],
				qd: 'Systolic below 120 and diastolic below 80',
				qw: [
					'Systolic below 160 and diastolic below 100',
					'Systolic above 140 and diastolic above 90',
					'Systolic below 80 and diastolic below 40'
				],
				e: 'MedlinePlus states the top number should be below 120 and the bottom number below 80. That is written as 120/80 mm Hg.',
				u: 'https://medlineplus.gov/ency/article/007490.htm',
				s: 'MedlinePlus: Blood Pressure Measurement'
			},
			{
				t: 'Which fingers should be used to take a radial pulse?',
				d: 'The index and middle fingers',
				c: 0,
				w: [
					'The thumb and index finger',
					'The ring finger and little finger',
					'The thumb by itself'
				],
				qd: 'The index and middle fingers',
				qw: [
					'The thumb and index finger',
					'The ring finger and little finger',
					'The thumb by itself'
				],
				e: 'MedlinePlus describes placing the index and middle fingers below the base of the thumb on the opposite wrist. The thumb has its own pulse and can cause a false count.',
				u: 'https://medlineplus.gov/ency/article/003399.htm',
				s: 'MedlinePlus: Pulse'
			},
			{
				t: 'Where is the radial pulse found?',
				d: 'On the wrist, below the base of the thumb',
				c: 0,
				w: [
					"On the side of the neck, beside the Adam's apple",
					'Behind the knee in the back of the leg',
					'On the top or inner side of the foot'
				],
				qd: 'On the wrist, below the base of the thumb',
				qw: [
					"On the side of the neck, beside the Adam's apple",
					'Behind the knee in the back of the leg',
					'On the top or inner side of the foot'
				],
				e: "The radial pulse is felt on the inner wrist below the base of the thumb. The carotid pulse is in the neck beside the Adam's apple.",
				u: 'https://medlineplus.gov/ency/article/003399.htm',
				s: 'MedlinePlus: Pulse'
			},
			{
				t: 'If you count 18 pulse beats in 15 seconds, what is the heart rate?',
				d: '72 beats per minute',
				c: 0,
				w: ['36 beats per minute', '54 beats per minute', '90 beats per minute'],
				qd: '72 beats per minute',
				qw: ['36 beats per minute', '54 beats per minute', '90 beats per minute'],
				e: 'MedlinePlus says a 15 second count can be multiplied by 4. Eighteen beats times 4 equals 72 beats per minute.',
				u: 'https://medlineplus.gov/ency/article/003399.htm',
				s: 'MedlinePlus: Pulse'
			},
			{
				t: 'How long should a patient rest before a blood pressure reading?',
				d: 'At least 5 minutes',
				c: 0,
				w: ['At least 30 seconds', 'At least 1 hour', 'At least 4 hours'],
				qd: 'At least 5 minutes',
				qw: ['At least 30 seconds', 'At least 1 hour', 'At least 4 hours'],
				e: 'MedlinePlus advises resting at least 5 minutes before measuring, and notes that 10 minutes is better. Recent activity can raise the reading.',
				u: 'https://medlineplus.gov/ency/article/007490.htm',
				s: 'MedlinePlus: Blood Pressure Measurement'
			},
			{
				t: 'Within what time before a blood pressure check should caffeine and tobacco be avoided?',
				d: '30 minutes',
				c: 0,
				w: ['5 minutes', '6 hours', '24 full hours'],
				qd: '30 minutes',
				qw: ['5 minutes', '6 hours', '24 full hours'],
				e: 'MedlinePlus advises not measuring within 30 minutes of eating, having caffeine, or using tobacco. These can raise blood pressure temporarily.',
				u: 'https://medlineplus.gov/ency/article/007490.htm',
				s: 'MedlinePlus: Blood Pressure Measurement'
			},
			{
				t: 'Where should the blood pressure cuff be placed on the arm?',
				d: 'On the bare upper arm, about 1 inch above the elbow crease',
				c: 0,
				w: [
					'Over a rolled up shirt sleeve, just below the shoulder joint',
					'On the forearm, about 2 inches below the elbow crease',
					'Over the elbow joint, centered on the elbow crease'
				],
				qd: 'On the bare upper arm, about 1 inch above the elbow crease',
				qw: [
					'Over a rolled up shirt sleeve, just below the shoulder joint',
					'On the forearm, about 2 inches below the elbow crease',
					'Over the elbow joint, centered on the elbow crease'
				],
				e: 'MedlinePlus says to wrap the cuff snugly on the bare upper arm with its lower edge about 1 inch above the elbow crease. The arm should be supported at heart level.',
				u: 'https://medlineplus.gov/ency/article/007490.htm',
				s: 'MedlinePlus: Blood Pressure Measurement'
			},
			{
				t: "How should the patient's arm be positioned during a blood pressure reading?",
				d: 'Supported at heart level',
				c: 0,
				w: [
					'Raised above the head',
					'Hanging down at the side',
					"Resting on the patient's lap"
				],
				qd: 'Supported at heart level',
				qw: [
					'Raised above the head',
					'Hanging down at the side',
					"Resting on the patient's lap"
				],
				e: 'MedlinePlus says the arm should be supported so it rests at heart level. A position above or below the heart changes the reading.',
				u: 'https://medlineplus.gov/ency/article/007490.htm',
				s: 'MedlinePlus: Blood Pressure Measurement'
			},
			{
				t: 'Where is the carotid pulse checked?',
				d: "On the neck, beside the Adam's apple",
				c: 0,
				w: [
					'On the wrist, below the base of the thumb',
					'Behind the knee',
					'On the top of the foot'
				],
				qd: "On the neck, beside the Adam's apple",
				qw: [
					'On the wrist, below the base of the thumb',
					'Behind the knee',
					'On the top of the foot'
				],
				e: "MedlinePlus describes checking the neck pulse beside the Adam's apple. Check one side at a time, never both sides of the neck at once.",
				u: 'https://medlineplus.gov/ency/article/003399.htm',
				s: 'MedlinePlus: Pulse'
			},
			{
				t: 'What happens in osteoarthritis?',
				d: 'The cartilage in the joints breaks down',
				c: 1,
				w: [
					'The immune system attacks the joint lining',
					'Uric acid crystals form in the big toe',
					'Bacteria infect the joint fluid'
				],
				qd: 'The cartilage in the joints breaks down',
				qw: [
					'The immune system attacks the joint lining',
					'Uric acid crystals form in the big toe',
					'Bacteria infect the joint fluid'
				],
				e: 'NIAMS explains that in osteoarthritis the cartilage that cushions the ends of bones breaks down. This leads to pain, stiffness, and swelling.',
				u: 'https://www.niams.nih.gov/health-topics/osteoarthritis',
				s: 'NIAMS: Osteoarthritis'
			},
			{
				t: 'What kind of disease is rheumatoid arthritis?',
				d: 'An autoimmune disease that attacks the joints',
				c: 1,
				w: [
					'A wear and tear disease of the joint cartilage',
					'A bone infection caused by bacteria',
					'A vitamin deficiency that softens bones'
				],
				qd: 'An autoimmune disease that attacks the joints',
				qw: [
					'A wear and tear disease of the joint cartilage',
					'A bone infection caused by bacteria',
					'A vitamin deficiency that softens bones'
				],
				e: 'NIAMS describes rheumatoid arthritis as an autoimmune disease in which the immune system attacks the joint lining. It often affects the same joints on both sides of the body.',
				u: 'https://www.niams.nih.gov/health-topics/rheumatoid-arthritis',
				s: 'NIAMS: Rheumatoid Arthritis'
			},
			{
				t: 'Which condition makes bones weak and more likely to break?',
				d: 'Osteoporosis',
				c: 1,
				w: ['Osteoarthritis', 'Gout', 'Bursitis'],
				qd: 'Osteoporosis',
				qw: ['Osteoarthritis', 'Gout', 'Bursitis'],
				e: 'MedlinePlus describes osteoporosis as a disease that thins and weakens bones so they break easily. Hip, spine, and wrist fractures are common.',
				u: 'https://medlineplus.gov/osteoporosis.html',
				s: 'MedlinePlus: Osteoporosis'
			},
			{
				t: 'What is aphasia?',
				d: 'A disorder of language, often after a stroke',
				c: 1,
				w: [
					'A disorder of swallowing food and drinking liquid',
					'A loss of vision in one eye',
					'A loss of balance when standing'
				],
				qd: 'A disorder of language, often after a stroke',
				qw: [
					'A disorder of swallowing food and drinking liquid',
					'A loss of vision in one eye',
					'A loss of balance when standing'
				],
				e: 'NIDCD describes aphasia as a disorder that affects the ability to speak, understand, read, or write. It most often follows a stroke.',
				u: 'https://www.nidcd.nih.gov/health/aphasia',
				s: 'NIDCD: Aphasia'
			},
			{
				t: 'What is dysphagia?',
				d: 'Difficulty swallowing',
				c: 1,
				w: ['Difficulty speaking', 'Difficulty hearing', 'Difficulty walking steadily'],
				qd: 'Difficulty swallowing',
				qw: ['Difficulty speaking', 'Difficulty hearing', 'Difficulty walking steadily'],
				e: 'MedlinePlus describes dysphagia as a swallowing disorder. People with dysphagia may choke or have food or liquid enter the airway.',
				u: 'https://medlineplus.gov/swallowingdisorders.html',
				s: 'MedlinePlus: Swallowing Disorders'
			},
			{
				t: 'When has a woman reached menopause?',
				d: 'After 12 months in a row without a period',
				c: 1,
				w: [
					'After her first missed period',
					'After 3 months of irregular, heavy periods',
					'After her first hot flash'
				],
				qd: 'After 12 months in a row without a period',
				qw: [
					'After her first missed period',
					'After 3 months of irregular, heavy periods',
					'After her first hot flash'
				],
				e: 'NIA explains that menopause is confirmed after a woman has gone 12 months in a row without a period. The average age in the United States is about 52.',
				u: 'https://www.nia.nih.gov/health/menopause/what-menopause',
				s: 'NIA: What Is Menopause?'
			},
			{
				t: 'What is the average age of menopause in the United States?',
				d: 'About 52',
				c: 1,
				w: ['About 35', 'About 42', 'About 65'],
				qd: 'About 52',
				qw: ['About 35', 'About 42', 'About 65'],
				e: 'NIA lists the average age of menopause as about 52. The years leading up to it are called perimenopause.',
				u: 'https://www.nia.nih.gov/health/menopause/what-menopause',
				s: 'NIA: What Is Menopause?'
			},
			{
				t: 'Why is dysphagia a safety concern during meals?',
				d: 'Food or liquid may enter the airway',
				c: 1,
				w: [
					'Food may taste too salty to the patient',
					'The patient may eat too fast and gain weight',
					'The patient may not like hospital food'
				],
				qd: 'Food or liquid may enter the airway',
				qw: [
					'Food may taste too salty to the patient',
					'The patient may eat too fast and gain weight',
					'The patient may not like hospital food'
				],
				e: 'Swallowing problems can let food or liquid pass into the airway and lungs. MedlinePlus notes this can cause choking or pneumonia.',
				u: 'https://medlineplus.gov/swallowingdisorders.html',
				s: 'MedlinePlus: Swallowing Disorders'
			},
			{
				t: 'What is the semi-Fowler position?',
				d: 'Head of the bed raised 30 to 45 degrees',
				c: 2,
				w: [
					'Lying flat on the back with no pillow at all',
					'Lying face down with arms at the sides',
					'Sitting straight up at 90 degrees'
				],
				qd: 'Head of the bed raised 30 to 45 degrees',
				qw: [
					'Lying flat on the back with no pillow at all',
					'Lying face down with arms at the sides',
					'Sitting straight up at 90 degrees'
				],
				e: 'StatPearls describes semi-Fowler as the head raised 30 to 45 degrees. High Fowler raises the patient to about 90 degrees.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK513320/',
				s: 'NCBI Bookshelf (StatPearls): Anatomy, Patient Positioning'
			},
			{
				t: 'Which position has the patient lying face down?',
				d: 'Prone position',
				c: 2,
				w: ['Supine position', 'High Fowler position', 'Semi-Fowler position'],
				qd: 'Prone position',
				qw: ['Supine position', 'High Fowler position', 'Semi-Fowler position'],
				e: 'In the prone position the patient lies on the abdomen, face down. Supine is the opposite, lying on the back.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK513320/',
				s: 'NCBI Bookshelf (StatPearls): Anatomy, Patient Positioning'
			},
			{
				t: 'Which position has the patient sitting upright at about 90 degrees?',
				d: 'High Fowler',
				c: 2,
				w: ['Semi-Fowler', 'Supine', 'Prone'],
				qd: 'High Fowler',
				qw: ['Semi-Fowler', 'Supine', 'Prone'],
				e: 'StatPearls describes high Fowler as the patient sitting up at about 90 degrees. It can help patients who are short of breath.',
				u: 'https://www.ncbi.nlm.nih.gov/books/NBK513320/',
				s: 'NCBI Bookshelf (StatPearls): Anatomy, Patient Positioning'
			},
			{
				t: 'How often should a bedbound patient be repositioned to prevent pressure sores?',
				d: 'At least every 2 hours',
				c: 2,
				w: [
					'Once every 12 hours',
					'Once a day at bath time',
					'Every 30 minutes around the clock'
				],
				qd: 'At least every 2 hours',
				qw: [
					'Once every 12 hours',
					'Once a day at bath time',
					'Every 30 minutes around the clock'
				],
				e: 'MedlinePlus advises changing position at least every 2 hours in bed. Pressure over bony areas cuts off blood flow and damages skin.',
				u: 'https://medlineplus.gov/pressuresores.html',
				s: 'MedlinePlus: Pressure Sores'
			},
			{
				t: 'Where do pressure sores most often form?',
				d: 'Over bony areas like hips, heels, and tailbone',
				c: 2,
				w: [
					'On the palms of the hands and on the fingertips',
					'On the face and the front of the neck',
					'On the inside of the upper arm'
				],
				qd: 'Over bony areas like hips, heels, and tailbone',
				qw: [
					'On the palms of the hands and on the fingertips',
					'On the face and the front of the neck',
					'On the inside of the upper arm'
				],
				e: 'MedlinePlus notes pressure sores form where bones are close to the skin, such as the hips, heels, ankles, and tailbone. Pressure reduces blood flow there.',
				u: 'https://medlineplus.gov/pressuresores.html',
				s: 'MedlinePlus: Pressure Sores'
			},
			{
				t: 'How is a clean catch urine sample collected?',
				d: 'Clean the area, start voiding, then catch midstream',
				c: 3,
				w: [
					'Collect the very first drops of urine into the cup right away',
					'Collect urine from the toilet bowl afterward',
					'Collect the last drops after voiding is done'
				],
				qd: 'Clean the area, start voiding, then catch midstream',
				qw: [
					'Collect the very first drops of urine into the cup right away',
					'Collect urine from the toilet bowl afterward',
					'Collect the last drops after voiding is done'
				],
				e: 'MedlinePlus instructs cleaning the area, urinating a small amount into the toilet, then collecting the midstream sample. This reduces contamination from the skin.',
				u: 'https://medlineplus.gov/ency/article/007487.htm',
				s: 'MedlinePlus: Clean Catch Urine Sample'
			},
			{
				t: 'Where should the drainage bag of an indwelling catheter be kept?',
				d: 'Below the level of the bladder',
				c: 3,
				w: [
					'Above the level of the bladder',
					'On the bed next to the pillow',
					"Clamped shut on the patient's lap"
				],
				qd: 'Below the level of the bladder',
				qw: [
					'Above the level of the bladder',
					'On the bed next to the pillow',
					"Clamped shut on the patient's lap"
				],
				e: 'MedlinePlus advises keeping the drainage bag below the bladder so urine does not flow back. Backflow raises the risk of infection.',
				u: 'https://medlineplus.gov/ency/patientinstructions/000140.htm',
				s: 'MedlinePlus: Indwelling Catheter Care'
			},
			{
				t: 'What should be done before touching a urinary catheter or drainage bag?',
				d: 'Wash hands well',
				c: 3,
				w: ['Shake the bag', 'Loosen the tube', 'Raise the bag'],
				qd: 'Wash hands well',
				qw: ['Shake the bag', 'Loosen the tube', 'Raise the bag'],
				e: 'MedlinePlus advises washing hands before and after handling the catheter or bag. Clean hands lower the risk of a urinary tract infection.',
				u: 'https://medlineplus.gov/ency/patientinstructions/000140.htm',
				s: 'MedlinePlus: Indwelling Catheter Care'
			},
			{
				t: 'What is total parenteral nutrition (TPN)?',
				d: 'Nutrition given through a vein, bypassing digestion',
				c: 3,
				w: [
					'Nutrition given through a feeding tube into the stomach',
					'Food blended into liquid and taken by mouth',
					'A diet plan of three meals a day'
				],
				qd: 'Nutrition given through a vein, bypassing digestion',
				qw: [
					'Nutrition given through a feeding tube into the stomach',
					'Food blended into liquid and taken by mouth',
					'A diet plan of three meals a day'
				],
				e: 'MedlinePlus describes TPN as feeding through a vein that bypasses the digestive system. It is used when a person cannot get enough nutrition by eating.',
				u: 'https://medlineplus.gov/ency/patientinstructions/000177.htm',
				s: 'MedlinePlus: Total Parenteral Nutrition'
			},
			{
				t: 'Which finding is a common sign of dehydration?',
				d: 'Dark yellow urine and a dry mouth',
				c: 3,
				w: [
					'Pale, clear urine and a moist mouth',
					'Weight gain and swollen ankles',
					'A slow heart rate and warm hands'
				],
				qd: 'Dark yellow urine and a dry mouth',
				qw: [
					'Pale, clear urine and a moist mouth',
					'Weight gain and swollen ankles',
					'A slow heart rate and warm hands'
				],
				e: 'MedlinePlus lists thirst, dry mouth, dark yellow urine, and urinating less as signs of dehydration. Dizziness can also occur.',
				u: 'https://medlineplus.gov/dehydration.html',
				s: 'MedlinePlus: Dehydration'
			}
		]
	}
];

/** The deck for a study topic slug, or null when the slug has no generated deck. */
export function getStudyDeck(slug: string): StudyDeck | null {
	return STUDY_DECKS.find((deck) => deck.slug === slug) ?? null;
}

export { studyDeckPracticePath } from './source-study-deck-index';
