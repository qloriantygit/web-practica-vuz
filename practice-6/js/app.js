const root = document.documentElement;
const themeToggle = document.querySelector('#theme-toggle');
const dialog = document.querySelector('#settings-dialog');

function toggleTheme() {
  const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
  root.dataset.theme = next;
  themeToggle.setAttribute('aria-pressed', String(next === 'dark'));
  themeToggle.textContent = next === 'dark' ? '☀️ Светлая тема' : '🌙 Сменить тему';
}
themeToggle.addEventListener('click', toggleTheme);

// Нативное модальное окно: фон недоступен, Escape закрывает окно.
for (const trigger of document.querySelectorAll('#open-dialog, [data-open-dialog]')) {
  trigger.addEventListener('click', () => { if (!dialog.open) dialog.showModal(); });
}

const form = document.querySelector('#demo-form');
const requiredInputs = [...form.querySelectorAll('input[required]')];
const defaultHints = new Map(requiredInputs.map(input => [input, document.getElementById(input.getAttribute('aria-describedby')).textContent]));
function validate(input) {
  const invalid = !input.checkValidity() || !input.value.trim();
  input.setAttribute('aria-invalid', String(invalid));
  const hint = document.getElementById(input.getAttribute('aria-describedby'));
  hint.textContent = invalid
    ? (input.type === 'email' ? 'Введите корректный адрес электронной почты.' : 'Введите имя сотрудника.')
    : defaultHints.get(input);
  return !invalid;
}
for (const input of requiredInputs) {
  input.addEventListener('blur', () => validate(input));
  input.addEventListener('input', () => {
    if (input.hasAttribute('aria-invalid')) validate(input);
  });
}
form.addEventListener('submit', event => {
  event.preventDefault();
  const errors = requiredInputs.filter(input => !validate(input));
  document.querySelector('#form-feedback').textContent = errors.length ? 'Исправьте поля формы.' : 'Данные прошли проверку.';
  if (errors.length) errors[0].focus();
});

const alerts = document.querySelector('.alerts-stack');
const initialAlerts = alerts.innerHTML;
alerts.addEventListener('click', (event) => {
  const dismiss = event.target.closest('.ui-alert__dismiss');
  if (dismiss) {
    const alert = dismiss.closest('.ui-alert');
    const next = alert.nextElementSibling?.querySelector('.ui-alert__dismiss') || alert.previousElementSibling?.querySelector('.ui-alert__dismiss') || document.querySelector('#restore-alerts');
    alert.remove();
    next.focus();
  }
});
document.querySelector('#restore-alerts').addEventListener('click', () => { alerts.innerHTML = initialAlerts; });
for (const input of document.querySelectorAll('.ui-switch input')) {
  input.addEventListener('change', () => {
    document.querySelector('#switch-feedback').textContent = `${input.closest('.ui-switch').querySelector('strong').textContent}: ${input.checked ? 'включено' : 'выключено'}`;
  });
}

// Демонстрационное действие изолированного виджета подрядчика.
document.querySelector(".legacy-action").addEventListener("click", () => {
  document.querySelector(".legacy-feedback").hidden = false;
});
