/**
 * Lumis usability test form (CP1 section 3.6.2): consent, three tasks, SUS, then the USE questionnaire.
 *
 * How to use:
 *   1. Go to https://script.google.com, click New project, delete what is there and paste this whole file.
 *   2. Click Run (function createLumisTestForm). Allow the permissions it asks for (it only creates a form in your Drive).
 *   3. Open View > Logs (or Execution log). Copy the SHARE link and send it to testers. The EDIT link is for you.
 *
 * Responses: in the form, Responses > Link to Sheets. SUS items are [SUS1] to [SUS10] on a 1 to 5 scale.
 */

function createLumisTestForm() {
  var form = FormApp.create('Lumis Usability Test');

  form.setDescription(
    'Thank you for helping test Lumis, my final-year Capstone project at Sunway University ' +
    '(supervisor: Ms Foo Jinny).\n\n' +
    'Lumis screens a photo of a skin concern, shows which common condition it most resembles and how sure it is, ' +
    'and helps you find a dermatologist nearby. This test checks how easy the app is to use. It tests the app, not you.\n\n' +
    'What you will do (about 15 minutes): use Lumis on the test phone to do three short tasks with the two sample ' +
    'photos already saved on it, then answer the questions in this form on your own phone.\n\n' +
    'Please read before you start:\n' +
    '- Use only the two sample photos on the test phone. Please do not photograph your own skin.\n' +
    '- This form does not collect your name or email. Your answers are used only in my project report, as totals and short quotes without names.\n' +
    '- The app asks you to make a test account (any email address works). It is deleted after your session, together with its screenings.\n' +
    '- Taking part is voluntary and you can stop at any time.\n' +
    '- Lumis is a screening aid, not a diagnosis. The results are about the sample photos, not about you.\n\n' +
    'Questions: lumisapp@proton.me'
  );
  form.setProgressBar(true);
  form.setCollectEmail(false);

  var LOW = 'Strongly disagree';
  var HIGH = 'Strongly agree';
  function scale(title) {
    form.addScaleItem().setTitle(title).setBounds(1, 5).setLabels(LOW, HIGH).setRequired(true);
  }
  function done(title) {
    form.addMultipleChoiceItem()
      .setTitle(title)
      .setChoiceValues(['Yes, without help', 'Yes, but it was difficult', 'No, I could not finish it'])
      .setRequired(true);
  }

  // ---------- Consent ----------
  form.addCheckboxItem()
    .setTitle('Consent')
    .setChoiceValues(['I have read the information above, I am 18 or older, and I agree to take part.'])
    .setRequired(true);

  // ---------- About you ----------
  form.addPageBreakItem()
    .setTitle('About you')
    .setHelpText('A few general questions.');
  form.addMultipleChoiceItem()
    .setTitle('[D1] What is your age group?')
    .setChoiceValues(['18-24', '25-34', '35-44', '45-54', '55 and above'])
    .setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('[D2] What is your role?')
    .setChoiceValues(['Student', 'Healthcare worker', 'General public', 'Other'])
    .setRequired(true);
  form.addScaleItem()
    .setTitle('[D3] How familiar are you with health or symptom-checker mobile apps?')
    .setBounds(1, 5).setLabels('Not familiar at all', 'Extremely familiar').setRequired(true);
  form.addScaleItem()
    .setTitle('[D4] How often do you notice skin concerns that make you consider seeing a doctor?')
    .setBounds(1, 5).setLabels('Never', 'Very often').setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('[D5] Which test phone did you use?')
    .setChoiceValues(['iPhone', 'Android'])
    .setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('[D6] Which language did you use the app in?')
    .setChoiceValues(['English', 'Bahasa Melayu', 'Chinese'])
    .setRequired(true);

  // ---------- Task 1 ----------
  form.addPageBreakItem()
    .setTitle('Task 1: Screen a photo')
    .setHelpText(
      'Open Lumis and make an account. Then screen Sample photo A: tap Start a screening and choose the photo ' +
      'from your gallery. Answer the questions in the app if you like (they are optional). ' +
      'Come back to this form when you see the result.');
  done('[T1a] Did you get a result for Sample photo A?');
  form.addTextItem()
    .setTitle('[T1b] What did Lumis show? (the condition, and the confidence word under it)')
    .setRequired(false);
  form.addParagraphTextItem()
    .setTitle('[T1c] Was anything confusing or slow? (optional)')
    .setRequired(false);

  // ---------- Task 2 ----------
  form.addPageBreakItem()
    .setTitle('Task 2: Understand a result')
    .setHelpText('Now screen Sample photo B the same way. Read the result screen, then answer below.');
  done('[T2a] Did you get a result for Sample photo B?');
  form.addParagraphTextItem()
    .setTitle('[T2b] In your own words, what does the confidence shown on this result mean?')
    .setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('[T2c] If this were your own skin, what would you do next?')
    .setChoiceValues([
      'Nothing, it is probably fine',
      'Keep an eye on it and check again later',
      'See a doctor or dermatologist',
      'I am not sure'])
    .setRequired(true);

  // ---------- Task 3 ----------
  form.addPageBreakItem()
    .setTitle('Task 3: Find a clinic')
    .setHelpText(
      'From the result, find the dermatology clinic nearest to you and open its directions or phone number. ' +
      'You can allow or refuse location access; both are fine.');
  done('[T3a] Did you find a clinic and open its directions or phone number?');
  form.addTextItem()
    .setTitle('[T3b] Which clinic did you pick? (optional)')
    .setRequired(false);

  // ---------- SUS ----------
  form.addPageBreakItem()
    .setTitle('Your overall experience (part 1 of 2)')
    .setHelpText('System Usability Scale. Answer quickly; your first reaction is best. 1 = strongly disagree, 5 = strongly agree.');
  scale('[SUS1] I think that I would like to use Lumis frequently.');
  scale('[SUS2] I found Lumis unnecessarily complex.');
  scale('[SUS3] I thought Lumis was easy to use.');
  scale('[SUS4] I think that I would need the support of a technical person to be able to use Lumis.');
  scale('[SUS5] I found the various functions in Lumis were well integrated.');
  scale('[SUS6] I thought there was too much inconsistency in Lumis.');
  scale('[SUS7] I would imagine that most people would learn to use Lumis very quickly.');
  scale('[SUS8] I found Lumis very cumbersome to use.');
  scale('[SUS9] I felt very confident using Lumis.');
  scale('[SUS10] I needed to learn a lot of things before I could get going with Lumis.');

  // ---------- USE questionnaire ----------
  form.addPageBreakItem()
    .setTitle('Your overall experience (part 2 of 2)')
    .setHelpText('Usefulness, ease of use, ease of learning and satisfaction. 1 = strongly disagree, 5 = strongly agree.');
  scale('[U1] Lumis helps me identify possible skin conditions more easily.');
  scale('[U2] The screening result helps me understand a skin concern better.');
  scale('[U3] The plain-language explanation of the result is helpful.');
  scale('[U4] The care suggestions provided are useful.');
  scale('[U5] The dermatologist recommendation feature helps me find appropriate care.');
  scale('[U6] Lumis helps me decide whether I should seek professional medical advice.');
  scale('[U7] Overall, Lumis is useful as a preliminary skin screening tool.');
  scale('[E1] The application is easy to navigate and use.');
  scale('[E2] Capturing or uploading a skin photo is simple.');
  scale('[E3] The app layout is well organized.');
  scale('[E4] I can get a screening result without unnecessary steps.');
  scale('[E5] The dermatologist locator is easy to use.');
  scale('[L1] I learned to use the application quickly.');
  scale('[L2] It was easy to understand how the main features work.');
  scale('[L3] I can easily remember how to perform tasks in the app.');
  scale('[L4] I could use the application without needing help or instructions.');
  scale('[S1] The Lumis interface is visually appealing.');
  scale('[S2] The app clearly communicates that it is a screening tool, not a diagnosis.');
  scale('[S3] Lumis provides a better first step than searching symptoms online.');
  scale('[S4] I am satisfied with the overall performance of Lumis.');
  scale('[S5] I would use this application if I had a skin concern in the future.');
  scale('[S6] I would recommend this application to others.');

  // ---------- Open feedback ----------
  form.addPageBreakItem().setTitle('Last questions');
  form.addParagraphTextItem()
    .setTitle('[F1] Did the app crash, freeze or show an error? If so, when?')
    .setRequired(false);
  form.addParagraphTextItem()
    .setTitle('[F2] If you used Malay or Chinese, did any wording look wrong or unnatural? Which?')
    .setRequired(false);
  form.addParagraphTextItem()
    .setTitle('[F3] Any other suggestions to improve Lumis?')
    .setRequired(false);

  form.setConfirmationMessage(
    'Thank you for taking part! Your test account will be deleted after the session.');

  Logger.log('EDIT (you):  ' + form.getEditUrl());
  Logger.log('SHARE (testers):  ' + form.getPublishedUrl());
}
