document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('internship-form');
  const skillInput = document.getElementById('skill-input');
  const chipsContainer = document.getElementById('chips-container');
  const hiddenSkills = document.getElementById('skills-hidden');
  const fileInput = document.getElementById('resume');
  const preview = document.getElementById('file-preview');

  // ----- Skill chips (optional) -----
  let skillsArray = [];

  // Initialize from hidden field (if form reloaded with data)
  if (hiddenSkills && hiddenSkills.value) {
    skillsArray = hiddenSkills.value.split(',').map(s => s.trim()).filter(s => s);
    skillsArray.forEach(skill => addChip(skill));
  }

  function addChip(skill) {
    if (skillsArray.includes(skill)) return;
    skillsArray.push(skill);
    const chip = document.createElement('span');
    chip.className = 'chip';
    chip.innerHTML = `${skill} <i class="fas fa-times"></i>`;
    chip.querySelector('i').addEventListener('click', () => {
      skillsArray = skillsArray.filter(s => s !== skill);
      chip.remove();
      updateHiddenField();
    });
    chipsContainer.appendChild(chip);
    updateHiddenField();
  }

  function updateHiddenField() {
    hiddenSkills.value = skillsArray.join(', ');
  }

  if (skillInput) {
    skillInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        const val = skillInput.value.trim();
        if (val && !skillsArray.includes(val)) {
          addChip(val);
        }
        skillInput.value = '';
      }
    });
  }

  // ----- File upload preview -----
  if (fileInput) {
    fileInput.addEventListener('change', () => {
      const file = fileInput.files[0];
      if (file) {
        const sizeKB = (file.size / 1024).toFixed(1);
        preview.innerHTML = `<i class="fas fa-file"></i> ${file.name} (${sizeKB} KB)`;
      } else {
        preview.innerHTML = '';
      }
    });

    const dropZone = document.querySelector('.drop-zone');
    if (dropZone) {
      dropZone.addEventListener('click', () => fileInput.click());
      dropZone.addEventListener('dragover', (e) => e.preventDefault());
      dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        fileInput.files = e.dataTransfer.files;
        fileInput.dispatchEvent(new Event('change'));
      });
    }
  }

  // ----- Basic client‑side validation (only required fields) -----
  form.addEventListener('submit', (e) => {
    let valid = true;
    const requiredInputs = form.querySelectorAll('input[required], select[required]');
    requiredInputs.forEach(input => {
      const msg = input.parentElement.querySelector('.error-msg');
      if (!input.value.trim()) {
        if (msg) msg.textContent = 'This field is required.';
        valid = false;
        input.classList.add('invalid');
      } else {
        if (msg) msg.textContent = '';
        input.classList.remove('invalid');
      }
    });
    if (!valid) {
      e.preventDefault();
      const firstInvalid = form.querySelector('.invalid');
      if (firstInvalid) firstInvalid.focus();
    }
  });
});