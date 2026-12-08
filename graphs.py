import argparse
import csv
import math
from bisect import bisect_left
from pathlib import Path

from model import forward_vertical

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def read_series(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def numbers(rows, key):
    return [float(r[key]) for r in rows]


def interpolate(times, values, t):
    j = bisect_left(times, t)
    if times[j] == t:
        return values[j]
    fraction = (t-times[j-1]) / (times[j]-times[j-1])
    return values[j-1] + fraction*(values[j]-values[j-1])


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--compare', action='store_true')
compare = parser.parse_args().compare
model = forward_vertical()
times = [row[0] for row in model]
if compare:
    samples = [r for r in read_series(Path(__file__).with_name('ksp.csv')) if times[0] <= float(r['time_s']) <= times[-1]]
    experiment_times = numbers(samples, 'time_s')
fig, axes = plt.subplots(2, 1, figsize=(7.1, 4.7), sharex=True, layout='constrained')
for ax, key, column, title, scale in zip(axes, ('height_m','vertical_speed_m_s'), (1, 2),
                                   ('Высота, км','Вертикальная скорость, м/с'), (1000,1)):
    values = [row[column] for row in model]
    ax.plot(times, [v/scale for v in values], color='#185c82', label='Модель')
    if compare:
        measured = numbers(samples, key)
        errors = [interpolate(times,values,t)-v for t,v in zip(experiment_times,measured)]
        ax.plot(experiment_times, [v/scale for v in measured], color='#af4b20',
                linestyle='--', linewidth=1.2, label='KSP')
        rms = math.sqrt(sum(x*x for x in errors)/len(errors))
        print(f'{key}: N={len(errors)}, RMSE={rms:.2f}, max|e|={max(map(abs,errors)):.2f} (СИ)')
    ax.set_ylabel(title)
    ax.grid(alpha=.22)
    ax.legend(loc='upper left', frameon=False)
axes[-1].set_xlabel('Время от старта, с')
fig.savefig('comparison.png' if compare else 'flight.png', dpi=175)
plt.close(fig)
if not compare:
    powered = [row for row in model if row[3] is not None]
    fig, ax = plt.subplots(figsize=(7.1,2.4), layout='constrained')
    ax.plot([row[0] for row in powered], [row[3]/1000 for row in powered], color='#185c82')
    ax.set(xlabel='Время от старта, с', ylabel='Масса, т')
    ax.grid(alpha=.22)
    fig.savefig('mass.png', dpi=175)
    plt.close(fig)
