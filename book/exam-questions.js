/**
 * Exam Questions Interactive Features
 * Handles collapsible exam questions with confirmation gates for solutions
 */

// Counter to track how many questions are currently expanded (for auto-numbering display)
let examQuestionCounter = 0;

/**
 * Toggle the main exam question expansion
 */
function toggleExamQuestion(questionId) {
  const content = document.getElementById('content-' + questionId);
  const arrow = document.querySelector('#exam-q-' + questionId + ' .exam-question-arrow');

  if (content.style.display === 'none') {
    content.style.display = 'block';
    arrow.textContent = '▼';
  } else {
    content.style.display = 'none';
    arrow.textContent = '▶';

    // Also collapse any open subboxes when closing the main question
    const howToAnswer = document.getElementById('how-' + questionId);
    const solution = document.getElementById('solution-' + questionId);

    if (howToAnswer && howToAnswer.style.display === 'block') {
      toggleExamSubbox('how-' + questionId);
    }
    if (solution && solution.style.display === 'block') {
      toggleExamSubbox('solution-' + questionId);
    }
  }
}

/**
 * Toggle exam subbox (how to answer - no confirmation needed)
 */
function toggleExamSubbox(subboxId) {
  const content = document.getElementById(subboxId);
  const header = content.previousElementSibling;
  const arrow = header.querySelector('.exam-subbox-arrow');

  if (content.style.display === 'none') {
    content.style.display = 'block';
    arrow.textContent = '▼';
  } else {
    content.style.display = 'none';
    arrow.textContent = '▶';
  }
}

/**
 * Show confirmation dialog before revealing solution
 * Implements two-stage confirmation with learning nudge
 */
function confirmShowSolution(solutionId) {
  const content = document.getElementById(solutionId);

  // If already expanded, just collapse it
  if (content.style.display === 'block') {
    toggleExamSubbox(solutionId);
    return;
  }

  // First stage: Ask if they attempted the question
  const attemptedQuestion = confirm("Have you attempted this question yourself?");

  if (attemptedQuestion) {
    // User says yes, show the solution
    toggleExamSubbox(solutionId);
  } else {
    // Second stage: Learning nudge with confirmation
    const confirmShow = confirm(
      "Example solutions are most valuable after you've attempted the question yourself. " +
      "Are you sure you want to see the solution now?"
    );

    if (confirmShow) {
      toggleExamSubbox(solutionId);
    }
    // If they say no, do nothing (solution stays collapsed)
  }
}

/**
 * Initialize exam questions on page load
 */
document.addEventListener('DOMContentLoaded', function() {
  // Reset counter for each chapter
  examQuestionCounter = 0;

  // Could add initialization logic here if needed
  // For example, restoring state from localStorage
});
