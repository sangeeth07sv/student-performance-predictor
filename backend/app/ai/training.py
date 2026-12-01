import numpy as np

from .regression_lab import build_lab

rng = np.random.default_rng(17)
hours = rng.uniform(0, 25, 500)
attendance = rng.uniform(50, 100, 500)
prior = rng.uniform(20, 95, 500)
scores = np.clip(7 + 1.1 * hours + .24 * attendance + .51 * prior + rng.normal(0, 6, 500), 0, 100)
router = build_lab(
    'student-performance', 'Student Performance Predictor',
    ['Weekly study hours', 'Attendance (%)', 'Prior score'],
    [(0, 25), (50, 100), (20, 95)],
    np.column_stack([hours, attendance, prior]), scores, [12, 85, 70], 'points',
)
