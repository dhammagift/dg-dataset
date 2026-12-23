#!/usr/bin/env python3
"""Apply the accepted findings of the agy Claude check (check_swap/out_*.json, reviewed by hand) to the edited copies.
Each rule: (id regex, old, new). Every change is logged to edited/changes.gem.jsonl."""
import glob, json, os, re
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BY = 'check_swap: Claude Sonnet 5.5 via agy, reviewed by Claude'
R = [
    (r'.', 'take pleasure in pain', 'take pleasure in what’s liable to pain'),            # SN 35.19/35.20/14.35, 22.29: substantivized
    (r'.', 'grasping what’s impermanent, liable to pain, and perishable', 'grasping what’s impermanent, painful, and perishable'),  # catechism: one form
    (r'.', 'pleasant, unpleasant, or neither painful nor pleasant', 'pleasant, painful, or neither painful nor pleasant'),
    (r'.', 'neither happiness nor pain', 'neither pleasure nor pain'),
    (r'.', 'is neither happy nor experiencing pain', 'is experiencing neither pleasure nor pain'),
    (r'.', 'is Neither Happy Nor Experiencing Pain', 'is Experiencing Neither Pleasure Nor Pain'),
    (r'^sn35\.244:', 'Entailing Pain', 'Subject to Pain'),
    (r'^sn35\.244:', 'things that entail pain', 'things that are subject to pain'),
    (r'.', 'With Pain as Outcome', 'With a Painful Outcome'),
    (r'^an10\.144:0\.3$', 'Result in Pain', 'With a Painful Result'),
    (r'.', 'harmful, and to pain', 'harmful, and painful'),
    (r'^an6\.63:44\.2$', '‘Pain should be known. And its source, diversity, result, cessation, and the practice that leads to its cessation',
     '‘Pain and discomfort should be known. And their source, diversity, result, cessation, and the practice that leads to their cessation'),
    (r'^pli-tv-bu-vb-pj1:5\.10\.4$', 'sad, sluggish, and depressed, experiencing pain and weighed down', 'sad, sluggish, uncomfortable, and depressed, weighed down'),
    (r'^pli-tv-bu-vb-ss5:1\.4\.2$', 'be miserable and uncomfortable, just as my girl is miserable and uncomfortable', 'be uncomfortable and unhappy, just as my girl is uncomfortable and unhappy'),  # 2026-12-22 Carbon: Brahmali has miserable = dukkhita (as 1.3.5 'unhappy and miserable' for duggatā dukkhitā), order reversed in this line
    (r'^an5\.49:2\.4$', 'was experiencing pain and was sad', 'was uncomfortable and sad'),
    (r'^an5\.(48|50):', 'you’re experiencing pain,', 'you’re uncomfortable,'),
    (r'^an10\.81:2\.11$', 'pain …', 'pains …'),
    (r'^snp4\.11:12\.2$', 'happiness and pain', 'pleasure and pain'),
]
# second pass: lines left unchanged (check_swap/out_unchanged_*.json), accepted
R += [
    (r'^an4\.66:3\.4$', 'that afflict and produce pain.', 'that afflict and have a painful outcome.'),
    (r'^iti43:5\.3$', 'the cessation of all painful things,', 'the cessation of all things subject to pain,'),
    (r'^an9\.41:10\.(7|10|11)$', 'bliss with equanimity', 'pleasure with equanimity'),
    (r'^thig16\.1:43\.2$', 'like scraps of meat, painful,', 'like scraps of meat, liable to pain,'),
]
# dukkhaṁ na phāsu: dukkha -> discomfort, na phāsu -> not at ease (owner 2026-12-21: "discomfort" stays for dukkha only)
R.append((r'^(ud4\.5|sn35\.151):', 'in pain and discomfort', 'in discomfort, not at ease'))
# First-truth list: "painful", with "too" where the Pali has -pi (owner 2026-12-21, supersedes 2026-12-14 "liable to pain"):
# "Rebirth too is painful; … not getting what you wish for, that too is painful. In brief, the five grasping aggregates are painful."
FTL = [(r'jātipi', r'\b([Rr]ebirth|[Bb]irth) is (?:liable to pain|painful)', r'\1 too is painful'),
       (r'jarāpi', r'\b(old age|[Oo]ld age) is liable to pain', r'\1 too is painful'),
       (r'byādhipi', r'\b([Ii]llness|[Ss]ickness) is liable to pain', r'\1 too is painful'),
       (r'maraṇampi', r'\b([Dd]eath) is liable to pain', r'\1 too is painful'),
       (r'upāyāsāpi', r'(distress) are liable to pain', r'\1 too are painful'),
       (r'tampi dukkh', r'(not getting what (?:you|one) (?:wish(?:es)? for|wants?)) is (?:liable to pain|painful)', r'\1, that too is painful'),
       (r'.', r'\b(is|are) liable to pain', r'\1 painful')]  # the rest of the list: no -pi
FTP = re.compile(r'(jāti|jarā|byādhi|maraṇam|upāyāsā|sampayogo|vippayogo|labhati tam|upādānakkhandhā)(pi)? dukkh', re.I)
# Similar list with -pi on every item (AN 6.45): "too" on every item, no other change (owner 2026-12-21)
R.append((r'^an6\.45:7\.1$', 'poverty, debt, interest, warnings, prosecution, and imprisonment are painful',
          'poverty too, debt too, interest too, warnings too, prosecution too, and imprisonment too are painful'))
# Headings whose Pali title has dukkha (owner 2026-12-21: headings without dukkha in the Pali stay as the translator has them)
R += [
    (r'^iti-name:34\.iti28$', 'Living in Suffering', 'Living in Pain'),          # Dukkhavihārasutta, as iti28:0.4
    (r'^mn-name:1[67]\.mn1[34]$', 'Mass of Suffering', 'Mass of Pain'),          # Mahā-/Cūḷadukkhakkhandhasutta
    (r'^sn-name:369\.sn12-dukkhavagga$', 'The Chapter on Suffering', 'The Chapter on Pain'),
    (r'^an7\.96-614:0\.3$', 'Observing Suffering in the Eye', 'Observing Pain in the Eye'),  # dukkhānupassī
]
# dukkha rendered in the neighbouring English line (verse realignment, "…pe…" abbreviation, catechism split over segments):
# the word is swapped where it stands (owner 2026-12-21); the neighbour's "no word in the translation" label is dropped (NBL below)
R += [
    (r'^dhp338:3$', 'suffering springs up', 'pain springs up'),
    (r'^(dhp221:3|sn1\.34:5\.3)$', 'Sufferings don’t', 'Pains don’t'),
    (r'^dhp186:4$', 'offer little gratification and much suffering.', 'offer little gratification and are liable to pain.'),
    (r'^dhp291:2$', 'by imposing suffering on others', 'by imposing pain on others'),
    (r'^(dhp402:2|snp3\.9:38\.2|iti97:9\.2|mn98:11\.28)$', 'the end of suffering in this life', 'the end of pain in this life'),
    (r'^thag17\.1:19\.3$', 'overcome by suffering', 'overcome by pain'),
    (r'^(thag21\.1:4[136]\.[13]|sn8\.10:[35]\.[13])$', 'gone beyond suffering', 'gone beyond pain'),
    (r'^(thag2\.36:[12]\.5|ud4\.4:10\.5)$', 'will suffering strike', 'will pain strike'),
    (r'^thag10\.6:9\.4$', 'the end of suffering', 'the end of pain'),
    (r'^thag7\.5:6\.2$', 'suffering, origin, path,', 'pain, origin, path,'),
    (r'^thag19\.1:4\.3$', 'the bringer of suffering', 'the bringer of pain'),
    (r'^snp5\.5:8\.3$', 'give up the suffering', 'give up the pain'),
    (r'^snp5\.5:10\.2$', 'give up suffering', 'give up pain'),
    (r'^thig7\.3:3\.2$', 'fall into suffering', 'fall into pain'),
    (r'^thig6\.3:6\.4$', 'released from all suffering', 'released from all pains'),
    (r'^thig13\.[34]:(16|6)\.4$', 'abandon all suffering', 'abandon all pain'),
    (r'^thig16\.1:25\.3$', 'rooted in birth, suffering—', 'rooted in birth, liable to pain—'),
    (r'^thig16\.1:45\.2$', 'so full of suffering', 'liable to much pain and discomfort'),
    (r'^(iti84:7\.4|iti3[56]:4\.6|an4\.25:3\.4)$', 'make an end of suffering', 'make an end of pain'),
    (r'^thig9\.1:3\.4$', 'making an end of suffering', 'making an end of pain'),
    (r'^an6\.23:2\.8$', 'not freed from suffering, disease', 'not freed from pain, disease'),
    (r'^pli-tv-kd1:1\.[46]\.4$', 'mass of suffering', 'mass of pain'),
    (r'^sn13\.\d:2\.4$', 'the suffering that’s over and done with', 'the pain that’s over and done with'),
    (r'^an8\.50:10\.2$', 'complete ending of suffering', 'complete ending of pain'),
    (r'^snp3\.6:40\.2$', 'any deed that results in suffering', 'any deed that has a painful result'),
    (r'.', 'grasping what’s impermanent, suffering, and perishable', 'grasping what’s impermanent, painful, and perishable'),
]
NBL = ['dhp221:4', 'dhp186:3', 'dhp291:1', 'dhp402:1', 'thag17.1:19.1', 'thag21.1:41.2', 'thag21.1:43.2', 'thag21.1:46.2',
       'thag10.6:9.3', 'thag7.5:6.4', 'thag19.1:4.1', 'snp3.9:38.1', 'snp5.5:8.4', 'snp5.5:10.1', 'thig6.3:6.3', 'thig13.3:16.3',
       'thig13.4:6.3', 'thig16.1:25.2', 'thig16.1:45.1', 'iti97:9.1', 'iti84:7.3', 'mn98:11.27', 'sn8.10:3.2', 'sn8.10:5.2',
       'sn1.34:5.4', 'iti35:4.5', 'iti36:4.5', 'an4.25:3.3', 'thig9.1:3.3', 'snp3.6:40.1']
# check_swap Neon pass 2026-12-21 (Gemini Neon High via agy, reviewed by Claude)
R += [
    (r'^an5\.48:7\.3$', 'that you’re uncomfortable,', 'that you’re sad and uncomfortable,'),  # socantaṁ dukhitaṁ: keep 'sad'
    (r'^an5\.48:8\.3$', 'their enemies experience pain,', 'their enemies are uncomfortable,'),
    (r'^an6\.63:40\.1$', 'source of pain?', 'source of pain and discomfort?'),  # as 39.1, 41.x, 42.x
    (r'^an6\.63:40\.2$', 'source of pain.', 'source of pain and discomfort.'),
    (r'^an6\.63:40\.[12]$', 'pain and discomfort and discomfort and discomfort and discomfort', 'pain and discomfort'),  # repair of an earlier non-idempotent rule
    (r'^an6\.63:44\.1$', 'understands pain in this way', 'understands pain and discomfort in this way'),
    (r'^an6\.63:44\.1$', 'the cessation of pain.', 'the cessation of pain and discomfort.'),
    (r'^dhp331:4$', 'giving up all pain is a blessing.', 'giving up all pain is pleasant.'),
    (r'^mn43:7\.5$', 'pain, and neither painful nor pleasant.', 'pain, and neither pain nor pleasure.'),
    (r'^mn136:6\.12$', 'one feels neither painful nor pleasant.', 'one feels neither pain nor pleasure.'),
    (r'^sn10\.7:7\.6$', 'that we live in pain,', 'that we live uncomfortably,'),
    (r'^sn21\.9:1\.3$', 'sitting there uncomfortable and sad', 'sitting there so uncomfortable and sad'),
    (r'^sn23\.16:0\.3$', 'Liable to Pain', 'Subject to Pain'),
    (r'^sn23\.40:1\.1$', 'liable to pain', 'subject to pain'),
    (r'^sn24\.42:0\.3$', 'Absolutely in Pain', 'Absolutely Experiencing Pain'),   # reverted: dukkhī 'experiencing pain' (owner 2026-12-10)
    (r'^sn24\.42:', 'is absolutely in pain', 'is absolutely experiencing pain'),
    (r'.', 'is experiencing neither pleasure nor pain, and healthy', 'is experiencing neither pleasure nor pain, and is healthy'),
    (r'^sn35\.243:', 'hurtful, and with a painful result, and leading to', 'hurtful, with a painful result, and leading to'),
    (r'^sn36\.2:3\.1$', '‘this is pain,', '‘this is liable to pain,'),
    (r'^thig10\.1:2\.4$', 'freed from all pain.', 'freed from all pains.'),
    (r'^thig7\.3:3\.4$', 'killing, caging, pain.', 'killing, caging, misery.'),  # parikilesa, not dukkha (verse lines inverted)
]
# Neon pass over unchanged lines 2026-12-21
R += [
    (r'^snp1\.3:27\.2$', 'it’s full of drawbacks.', 'it’s full of pain.'),   # dukkhamettha bhiyyo
    (r'^dhp291:1$', 'Seeking their own happiness', 'Seeking their own pleasure'),  # sukha paired with paradukkha (lines swapped)
]
# consistency pass 2026-12-22: identical Pali + identical original English -> one rendering
R += [
    (r'^dn33:1\.10\.55$', 'pleasure, pain, and neither painful nor pleasant.', 'pleasant, painful, and neither painful nor pleasant.'),  # three feelings, as dn34:1.4.11
    (r'^dn33:1\.10\.55$', 'pleasure, pain, and neither pain nor pleasure.', 'pleasant, painful, and neither painful nor pleasant.'),
    (r'^an7\.47:', 'which ripen and have a painful result', 'which have a painful outcome and result'),  # dukkhudrayāni dukkhavipākāni
    (r'^an7\.47:', 'which ripens and has a painful result', 'which has a painful outcome and result'),
    (r'^an5\.50:15\.3$', 'their enemies experience pain,', 'their enemies are uncomfortable,'),   # as an5.48:8.3
    (r'^an5\.50:14\.3$', 'that you’re uncomfortable,', 'that you’re sad and uncomfortable,'),   # as an5.48:7.3
    (r'^sn22\.79:3\.4$', 'pain, and neither painful nor pleasant.', 'pain, and neither pain nor pleasure.'),  # as mn43:7.5
    (r'^sn55\.40:[34]\.9$', 'When one is experiencing pain,', 'When one is experiencing discomfort,'),  # reverted: matches 'lives uncomfortably' in 3.8/4.8 (dukkhaṁ viharati; sn35.97 has dukkhaṁ hoti 'there's pain')
    (r'^snp3\.12:26\.1$', '‘this is pain,', '‘this is liable to pain,'),   # same verse on feelings as sn36.2:3.1
]
# Sujato / Brahmali render dukkha with another ordinary word (badly, hurt, joys and sorrows ...): swapped like the rest
# (owner 2026-12-22 "заменяй"); the term-only labels of these lines are dropped (NBL2 below)
SLEEP = r'^(dhp201:2|an3\.35:[4-7]\.[1-3]|an4\.70:4\.5|an7\.64:[29]\.2|snp4\.16:16\.2|sn3\.14:5\.2)$'
R += [
    (r'^dn8:3\.[45]$', 'who takes it easy', 'living with little pain'),
    (r'^dn16:(5\.21\.[13]|6\.12\.10)$', 'grief-stricken', 'afflicted with mental pain'),
    (r'^dn19:32\.5$', 'We have shared your joys and sorrows.', 'We have shared your pleasures and pains.'),
    (r'^dn31:21\.2$', 'the friend in good times and bad', 'the friend in pleasure and pain'),
    (r'^dn31:23\.[13]$', 'the same in good times and bad', 'the same in pleasure and pain'),
    (r'^sn3\.14:4\.3$', 'will have a bad night’s sleep', 'will have an uncomfortable night’s sleep'),
    (SLEEP, 'sleeps badly', 'sleeps uncomfortably'), (SLEEP, 'sleep badly', 'sleep uncomfortably'), (SLEEP, 'slept badly', 'slept uncomfortably'),
    (r'^sn9\.7:2\.4$', 'sharing their joys and sorrows', 'sharing their pleasures and pains'),
    (r'^snp5\.1:9\.4$', 'Bāvari became distressed.', 'Bāvari became uncomfortable.'),
    (r'^snp5\.1:11\.1$', 'anxious and distraught', 'anxious and uncomfortable'),
    (r'^(an3\.99:(1\.1|2\.[56])|an3\.137:1\.2)$', 'unpleasant to touch', 'uncomfortable to touch'),
    (r'^dhp83:3$', 'touched by sadness or happiness', 'touched by pain or pleasure'),
    (r'^ud4\.4:[56]\.[56]$', 'my head does hurt a little', 'my head is a little painful'),
    (r'^thag18\.1:23\.4$', 'when you ache,', 'when you’re experiencing pain,'),
    (r'^thig16\.1:4\.4$', 'they are beaten and tortured.', 'they are beaten, experiencing pain.'),
    (r'^thig16\.1:14\.1$', 'Upset, her mother', 'Uncomfortable, her mother'),
    (r'^thig16\.1:37\.4$', 'your parents are upset.', 'your parents are uncomfortable.'),
    (r'^cp9:54\.4$', 'my happiness and sadness', 'my pleasure and pain'),
    (r'^cp9:58\.2$', 'happiness or sadness', 'pleasure or pain'),
    (r'^cp31:9\.3$', 'It made me distraught,', 'It made me uncomfortable,'),
    (r'^pli-tv-bu-vb-pc65:1\.(9|12|15)$', ' will hurt.', ' will be painful.'),
    (r'^pli-tv-kd5:6\.2\.1$', 'stumps and thorns, hurting their feet.', 'stumps and thorns, and their feet were painful.'),
    (r'^pli-tv-kd6:12\.3\.1$', 'their eyes hurt.', 'their eyes were painful.'),
    (r'^pli-tv-kd15:14\.2\.2$', 'their feet hurt.', 'their feet were painful.'),
    (r'^pli-tv-kd15:16\.2\.20$', 'It hurt their hands.', 'Their hands were painful.'),
    (r'^pli-tv-kd15:27\.2\.[26]$', 'Their fingers hurt.', 'Their fingers were painful.'),
    (r'^pli-tv-kd15:27\.5\.17$', 'Their noses hurt.', 'Their noses were painful.'),
    (r'^pli-tv-kd15:37\.1\.128$', 'the fingers hurt;', 'the fingers are painful;'),
    (r'^pli-tv-pvr7:25\.20$', 'experiencing unpleasant feelings', 'experiencing painful feelings'),
    (r'^pli-tv-pvr7:25\.21$', 'experiencing neither pleasant nor unpleasant feelings', 'experiencing neither-painful-nor-pleasant feelings'),
    (r'^ud2\.6:6\.2$', 'the wanderer in agony.', 'the wanderer in pain.'),
    (r'^pli-tv-kd15:11\.5\.2$', 'They pricked their fingers.', 'Their fingers were painful.'),  # owner 2026-12-22: nothing to swap -> written from the Pali (Aṅguliyo dukkhā honti), as 27.2.2
]
NBL2 = ['dn8:3.4', 'dn8:3.5', 'dn16:5.21.1', 'dn16:5.21.3', 'dn16:6.12.10', 'dn19:32.5', 'dn31:21.2', 'dn31:23.1', 'dn31:23.3',
        'sn3.14:4.3', 'sn3.14:5.2', 'sn9.7:2.4', 'snp4.16:16.2', 'snp5.1:9.4', 'snp5.1:11.1', 'an3.35:4.2', 'an3.35:5.1', 'an3.35:6.3',
        'an3.35:7.1', 'an3.99:1.1', 'an3.99:2.5', 'an3.99:2.6', 'an3.137:1.2', 'an4.70:4.5', 'an7.64:2.2', 'an7.64:9.2', 'dhp83:3',
        'ud4.4:5.5', 'ud4.4:6.6', 'thag18.1:23.4', 'thig16.1:4.4', 'thig16.1:14.1', 'thig16.1:37.4', 'cp9:54.4', 'cp9:58.2', 'cp31:9.3',
        'pli-tv-bu-vb-pc65:1.9', 'pli-tv-bu-vb-pc65:1.12', 'pli-tv-bu-vb-pc65:1.15', 'pli-tv-kd5:6.2.1', 'pli-tv-kd6:12.3.1',
        'pli-tv-kd15:14.2.2', 'pli-tv-kd15:16.2.20', 'pli-tv-kd15:27.2.2', 'pli-tv-kd15:27.2.6', 'pli-tv-kd15:27.5.17',
        'pli-tv-kd15:37.1.128', 'pli-tv-pvr7:25.20', 'pli-tv-pvr7:25.21', 'ud2.6:6.2', 'pli-tv-kd15:11.5.2', 'dhp201:2']
NBL += NBL2
# owner 2026-12-22: nothing to swap and not a repeat of text above -> the line is written from the Pali,
# reusing the translator's own wording (from parallels); Claude agent review, checked by Claude
R += [
    (r'^mn37:3\.5$', 'pleasant, unpleasant, or neutral', 'pleasant, painful, or neither painful nor pleasant'),   # sukhaṁ vā dukkhaṁ vā adukkhamasukhaṁ vā (Pali in 3.6)
    (r'^snp3\.10:18\.4$', 'sees suffering in themselves.', 'sees pain in themselves.'),   # Dukkhaṁ mando paraloke (18.3, lines swapped)
    (r'^dn28:15\.4$', 'with features and details.', 'and they remember: ‘There, I was named this, my clan was that, I looked like this, and that was my food. This was how I felt pleasure and pain, and that was how my life ended. When I passed away from that place I was reborn somewhere else. There, too, I was named this, my clan was that, I looked like this, and that was my food. This was how I felt pleasure and pain, and that was how my life ended. When I passed away from that place I was reborn here.’ And so they recollect their many kinds of past lives, with features and details.'),   # Sujato's own wording, dn28:16.4 / dn1:1.31.2
    (r'^mn13:33-35\.3$', 'fourth absorption. At that time', 'giving up pleasure and pain, and ending former happiness and sadness, they enter and remain in the fourth absorption, without pleasure or pain, with pure equanimity and mindfulness. At that time'),
    (r'^mn44:25\.1$', '“What underlying tendencies underlie each of the three feelings?”', '“What underlying tendency underlies pleasant feeling? What underlying tendency underlies painful feeling? What underlying tendency underlies neither-painful-nor-pleasant feeling?”'),
    (r'^mn53:18\.5$', 'fourth absorption.', 'giving up pleasure and pain, and ending former happiness and sadness … fourth absorption.'),
]
NBL += ['dn28:15.4', 'mn13:33-35.3', 'mn44:25.1', 'mn53:18.5']
# Kiñca dukkhaṁ? answered by things (eye ..., form ...): substantivized adjective, as in the line before (2026-12-22)
R += [(r'^sn35\.(163|171-173|180-182):1\.[24]$', 'And what is pain?', 'And what is liable to pain?'),
      (r'^sn23\.15:1\.4$', 'What is pain?”', 'What is liable to pain?”')]
# Ja 18:1.2 dukkhāyaṁ = dukkho ayaṁ, adjective on jātisambhavo (independent review 2026-12-22)
R += [(r'^ja18:1\.2$', 'how this pain is created by birth,', 'how painful this arising through birth is,')]
# AN 10.17/10.18: keep Sujato's construction, the range with "and" as in AN 6.63 (owner 2026-12-21: no hyphen)
R.append((r'^an10\.1[78]:(1|2|11|12)\.2$', 'One without a protector lives uncomfortably.', 'Living without a protector is painful and uncomfortable.'))
# bahujana-asukhāya in a dukkha line: "unhappiness" -> "unpleasantness" (owner 2026-12-21: a-sukha = un-pleasant)
import sqlite3
ASUKHA = {k for k, t in sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True).execute(
    "select segment_id, txt from texts where kind='root' and (txt like '%bahujan%asukhāya%' or txt like '%bahujanāsukhāya%') and txt like '%dukkh%'")}
R.append(('^(' + '|'.join(map(re.escape, ASUKHA)) + ')$', 'unhappiness', 'unpleasantness'))
ROOT = dict(sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True).execute("select segment_id, txt from texts where kind='root'"))
# owner 2026-12-22: where the translator already has pain / painful, leave it (even if the form does not follow the Pali). Must stay last.
PAINREV = [["thig13.1:19.2", "to many pains;", "to so much pain;"], ["thig16.1:43.2", "meat, liable to pain,", "meat, painful,"], ["iti43:5.3", "all things subject to pain,", "all painful things,"], ["dn33:1.10.55", "pleasant, painful, and", "pleasure, pain, and"], ["dn33:1.11.141", "in the future.", "in future pain."], ["dn33:1.11.143", "in the future.", "in future pain."], ["an4.66:3.4", "and have a painful outcome.", "and produce pain."], ["mn45:2.3", "in the future.", "in future pain."], ["mn45:2.4", "in the future.", "in future pain."], ["mn45:3.1", "in the future?", "in future pain?"], ["mn45:4.34", "in the future.", "in future pain."], ["mn45:5.1", "in the future?", "in future pain?"], ["mn45:5.16", "in the future.", "in future pain."], ["mn46:5.3", "in the future.", "in future pain."], ["mn46:5.4", "in the future.", "in future pain."], ["mn46:6.1", "in the future, an", "in future pain, an"], ["mn46:6.2", "in the future.’", "in future pain.’"], ["mn46:7.1", "in the future, an", "in future pain, an"], ["mn46:10.1", "in the future, a", "in future pain, a"], ["mn46:10.2", "in the future.’", "in future pain.’"], ["mn46:11.1", "in the future, a", "in future pain, a"], ["mn46:14.1", "in the future?", "in future pain?"], ["mn46:14.13", "in the future.", "in future pain."], ["mn46:15.1", "in the future?", "in future pain?"], ["mn46:15.13", "in the future.", "in future pain."], ["mn46:18.9", "in the future, I", "in future pain, I"], ["mn46:19.11", "in the future, I", "in future pain, I"], ["sn22.60:9.4", "is liable to pain—soaked and", "is painful—soaked and"], ["sn22.60:10.5", "is liable to pain—soaked and", "is painful—soaked and"], ["sn14.34:3.2", "is liable to pain—soaked and", "is painful—soaked and"], ["sn14.34:4.4", "is liable to pain—soaked and", "is painful—soaked and"]]
R += [('^' + re.escape(k) + '$', b, a) for k, b, a in PAINREV]
R += [(r'^(dn33:1\.11\.14[13]|mn4[56]:)', 'has a painful result in future pain', 'results in future pain')]
log = open(f'{H}/edited/changes.gem.jsonl', 'a'); n = 0
for f in glob.glob(f'{H}/edited/*+edited+o/**/*.json', recursive=True):
    d = json.load(open(f)); ch = False
    for k, t in d.items():
        new = t
        for idr, a, b in R:
            if re.search(idr, k) and not (a in b and b in new): new = new.replace(a, b)  # idempotent when old is part of new
        # attributive adukkhamasukha: hyphenate before a noun (owner 2026-12-21: 'a neither-painful-nor-pleasant feeling', as Bodhi)
        new = re.sub(r'\b(neither) (painful) (nor) (pleasant)(?= (?:feelings?|release)\b)', r'\1-\2-\3-\4', new, flags=re.I)
        if FTP.search(ROOT.get(k, '')):
            for pr, a, b in FTL:
                if re.search(pr, ROOT[k], re.I): new = re.sub(a, b, new)
        if new != t:
            d[k] = new; ch = True; n += 1
            log.write(json.dumps({'id': k, 'before': t, 'after': new, 'by': BY}, ensure_ascii=False) + '\n')
            print(k, '|', new[:110])
    if ch: json.dump(d, open(f, 'w'), ensure_ascii=False, indent=2)
print('changed', n)
T = json.load(open(f'{H}/edited/terms.json')); tl = open(f'{H}/edited/terms_changes.jsonl', 'a'); m = 0
for k in NBL:
    if k in T:
        tl.write(json.dumps({'id': k, 'field': '(label removed)', 'before': T.pop(k), 'after': None, 'by': 'owner 2026-12-21: the word is in the neighbouring English line, swapped there'}, ensure_ascii=False) + '\n'); m += 1
json.dump(T, open(f'{H}/edited/terms.json', 'w'), ensure_ascii=False, indent=1)
print('labels removed', m)
