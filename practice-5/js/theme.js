// Настройки темы и плотности сохраняются независимо.
const root = document.documentElement;
const themeSelect = document.querySelector('#theme-select');
const densitySelect = document.querySelector('#density-select');
const demoAction = document.querySelector('#demo-action');
const demoFeedback = document.querySelector('#demo-feedback');

// Если браузер запретил хранилище, переключатели всё равно работают.
function readSetting(key) {
  try { return localStorage.getItem(key); }
  catch { return null; }
}

function saveSetting(key, value) {
  try { localStorage.setItem(key, value); }
  catch { /* Сохранение недоступно, текущий выбор уже применён. */ }
}

function applyTheme(choice) {
  if (!['auto', 'light', 'dark'].includes(choice)) choice = 'auto';
  if (choice === 'auto') root.removeAttribute('data-theme');
  else root.dataset.theme = choice;
  themeSelect.value = choice;
}

function applyDensity(choice) {
  if (!['ordinary', 'compact'].includes(choice)) choice = 'ordinary';
  if (choice === 'compact') root.dataset.density = choice;
  else root.removeAttribute('data-density');
  densitySelect.value = choice;
}

applyTheme(readSetting('atlas-theme'));
applyDensity(readSetting('atlas-density'));

themeSelect.addEventListener('change', () => {
  applyTheme(themeSelect.value);
  saveSetting('atlas-theme', themeSelect.value);
});

densitySelect.addEventListener('change', () => {
  applyDensity(densitySelect.value);
  saveSetting('atlas-density', densitySelect.value);
});

// Демонстрация работы основной кнопки, без серверной части.
demoAction.addEventListener('click', () => {
  demoFeedback.textContent = 'Демонстрация: действие выполнено, новая заявка создана.';
});
