(() => {
    const amountSlider = document.querySelector('#sorting-amount');
    const amountOutput = document.querySelector('#sorting-amount-value');
    if (amountSlider && amountOutput) {
        amountSlider.addEventListener('input', () => {
            amountOutput.value = amountSlider.value;
        });
    }

    const dataElement = document.querySelector('#sorting-steps');
    const barsElement = document.querySelector('#sorting-bars');
    if (!dataElement || !barsElement) return;

    const steps = JSON.parse(dataElement.textContent);
    if (!steps.length) return;
    if (steps[0].values.length > 40) barsElement.classList.add('has-many-bars');

    const playButton = document.querySelector('#sorting-play');
    const resetButton = document.querySelector('#sorting-reset');
    const speedControl = document.querySelector('#sorting-speed');
    const stepLabel = document.querySelector('#sorting-step');
    let currentStep = 0;
    let timer = null;

    function showStep(index) {
        currentStep = Math.max(0, Math.min(index, steps.length - 1));
        const step = steps[currentStep];
        const min = Math.min(...step.values);
        const max = Math.max(...step.values);
        const range = max - min;
        barsElement.replaceChildren(...step.values.map((value, position) => {
            const bar = document.createElement('span');
            bar.className = 'sorting-bar';
            if (step.sorted.includes(position)) bar.classList.add('is-sorted');
            if (step.active.includes(position)) bar.classList.add('is-active');
            const height = range === 0 ? 50 : 10 + ((value - min) / range) * 80;
            bar.style.height = `${height}%`;
            const state = step.active.includes(position)
                ? 'being compared'
                : step.sorted.includes(position) ? 'sorted' : 'not sorted yet';
            bar.setAttribute('aria-label', `${value}, ${state}`);
            const label = document.createElement('small');
            label.textContent = value;
            bar.append(label);
            return bar;
        }));
        stepLabel.textContent = `Step ${currentStep + 1} of ${steps.length}`;
    }

    function stop() {
        if (timer !== null) window.clearInterval(timer);
        timer = null;
        playButton.textContent = 'Play';
    }

    playButton.addEventListener('click', () => {
        if (timer !== null) {
            stop();
            return;
        }
        if (currentStep === steps.length - 1) showStep(0);
        playButton.textContent = 'Pause';
        timer = window.setInterval(() => {
            if (currentStep >= steps.length - 1) {
                stop();
                return;
            }
            showStep(currentStep + 1);
        }, Number(speedControl.value));
    });

    resetButton.addEventListener('click', () => {
        stop();
        showStep(0);
    });
    speedControl.addEventListener('input', () => {
        if (timer !== null) {
            stop();
            playButton.click();
        }
    });

    showStep(0);
})();
