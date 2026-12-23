// Checks that likely questions reach the right answer. Run from the repository root:  node site/tools/test_ask.mjs
import { readFileSync } from 'node:fs';
import knowledge from '../data/knowledge.js';
import { Ask } from '../js/ask-engine.js';
const report = JSON.parse(readFileSync(new URL('../data/report.json', import.meta.url), 'utf8'));
const T = `what is lumis|what
what does this app do|what
explain lumis like im five|what:simple
why did you make this|why
what problem are you solving|why
which diseases can it detect|conditions
why only 5 conditions|conditions
can it detect skin cancer|cancer
so what's the point of this app|why
why would someone use this instead of googling|google
can you guarantee the result|accuracy,wrong
how many layers does the neural network have|model
what happens if the wifi goes down|phone
is the data balanced|imbalance
how did you handle class imbalance|imbalance
how do you deal with overfitting|overfit
could someone upload a fake photo|fake
can another person see my results|security
do you sell my data|privacy
what if the doctor disagrees with lumis|disagree
what's the business model|business
did you get ethics approval|ethics
who are your competitors|different
what would you improve if you had more time|future
how many dermatologists are there in malaysia|dermcount
what is grad-cam|gradcam
is it tested by real doctors|validated
can i use it for my kid|audience
how do you deploy it|deploy
how many lines of code|loc
can it detect chickenpox|other
what is the capital of france|none
does it detect melanoma|cancer
is this a diagnosis|diagnosis
can it replace my doctor|diagnosis
how is this different from other apps|different
what is novel about your project|different
how does it work|how
how does it work in simple words|how:simple
how does it work in detail|how:detail
walk me through what happens after i take a photo|how
does the ai run on the phone|phone
does it work offline|phone
why is the model not on device|phone
what if i take a photo of my cat|photocheck,medicalno
what if the picture is not skin|photocheck
what happens if my skin is healthy|healthy
what about normal skin|healthy
do the questions affect the result|questions
where do the clinics come from|clinics
how do you find nearby dermatologists|clinics
how long does it take|speed
why is the first request slow|speed
is it available in malay|languages
what does high confidence mean|confidence
what does low mean|confidence
why no percentage|percentage
how is confidence calibrated|calibration
what is temperature scaling|calibration
why is scabies never high|scabies
what model do you use|model
what is medsiglip|model
how does the ai work|model
why not train your own cnn|whymedsiglip
why did you use logistic regression|whymedsiglip,model
what was the baseline|v1
why efficientnet over resnet|v1
why was v2 rejected|v2
why did accuracy drop on phone photos|gap
what is domain shift|gap
how did you train it|train
what dataset did you use|data
how many images did you train on|data
how did you clean the dataset|cleaning
did you test on malaysians|malaysian
how accurate is it|accuracy
how good is the model|accuracy
is it reliable|accuracy
which condition is it worst at|percondition
isnt 69% low|lowaccuracy
is 69 percent good enough|lowaccuracy
what is sensitivity|sensitivity
how do you know the test is fair|testing
did you write unit tests|softwaretests
does it work on dark skin|skintone
is it biased against darker skin|skintone
who labeled the skin types|tonelabels
what does claude do|claude
why not just use chatgpt|whynotclaude
how do you prevent hallucinations|hallucination
what if claude is down|hallucination
is this an ai agent|agent
do you store my photos|privacy
is my data safe|privacy
can i delete my data|privacy
how is it secured|security
how are passwords stored|security
is it approved as a medical device|ethics,diagnosis
what if it is wrong|wrong
what is your tech stack|stack
what programming language|stack
what is the architecture|architecture
how is the database structured|database
why neon instead of supabase|neon
why flutter|whyflutter
how much does it cost to run|cost
can it scale to thousands of users|scale
whats new in v1.2|v12
where is the code|opensource
can i download it from the app store|install
what did users say|usability
what is the sus score|usability
how many people tested it|participants,usability
did people understand low confidence|lowtask
what is wrong with question t2b|t2b
why didnt you pilot the questionnaire|t2b
why wasnt the wording of t2b piloted beforehand|t2b
was there a pilot study|t2b
is there a design flaw in your questionnaire|t2b
why did only 14 out of 21 people understand the low result|t2b,lowtask
why did seven participants get it wrong|t2b,lowtask
how would you fix t2b|t2b
what flaws did your user study have|t2b
did you meet your objectives|objectives
what are your research questions|rqs
what changed from your proposal|changes
what was the hardest part|challenges
how long did the project take|timeline
who built this|team
what are the limitations|limitations
what is next|future
what are your future plans|future
what is ringworm|tinea
is scabies contagious|scabiesinfo
are you chatgpt|site,whynotclaude
do i have eczema|medical
i have a rash on my arm what is it|medical
what cream should i use|medical
who won the world cup|none
what is the weather today|none
explain lumis like i am five|what
is it safe to use|trust
is my picture shared with anyone|privacy
does it work in penang|clinics
how is this better than google lens|google
who supervised you|team
what does sus mean|usability
how do you stop people from making fake accounts|v12
difference between v1 and v3|versions
why should i trust an ai with my health|trust
is the ai biased|skintone
i have a red itchy rash what is it|medical
write me a poem about cheese|none
hello|chat`.split('\n').map(l => l.split('|'));
let bad = 0;
for (const [q, want] of T) {
  const r = new Ask(knowledge, report).answer(q), [ids, mode] = want.split(':');
  const got = r.id || r.kind, ok = ids.split(',').includes(got) && (!mode || r.mode === mode);
  if (!ok) { bad++; console.log(`${q}  ->  ${got} (${r.mode}), wanted ${want}`); }
}
const a = new Ask(knowledge, report); a.answer('how accurate is it');
const f = a.answer('more detail'); if (f.id !== 'accuracy' || f.mode !== 'detail') { bad++; console.log('follow-up failed', f.id, f.mode); }
const s = a.answer('simpler please'); if (s.id !== 'accuracy' || s.mode !== 'simple') { bad++; console.log('simpler failed', s.id, s.mode); }
console.log(`${T.length + 2 - bad} of ${T.length + 2} questions answered as expected, ${knowledge.length} written answers`);
process.exitCode = bad ? 1 : 0;
