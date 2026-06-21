import io
import matplotlib.pyplot as plt
from PIL import Image as PILImage
from database import (
    get_all_processes,
    get_all_employees,
    count_tasks as count_tasks_sql,
)

def count_processes():    return len(get_all_processes())
def count_actors():       return len(get_all_employees())
def count_tasks():
    return count_tasks_sql()
def count_institutions():
    from database import get_all_institutions
    return len(get_all_institutions())

def count_departments():
    emps = get_all_employees()
    depts = {row[3] for row in emps if len(row) > 3 and row[3]}
    return len(depts)

def get_task_counts_per_actor():
    from database import get_connection
    c = get_connection().cursor()
    return c.execute('''
      SELECT a.name, COUNT(*) as cnt
        FROM tasks t JOIN actors a ON t.actor_id=a.id
       GROUP BY t.actor_id
       ORDER BY cnt DESC
    ''').fetchall()

def generate_heatmap_image(interactions):
    actors = sorted({i['from'] for i in interactions} | {i['to'] for i in interactions})
    n = len(actors)
    if n == 0:
        return PILImage.new('RGB', (400,300), 'white')
    idx = {a:i for i,a in enumerate(actors)}
    mat = [[0]*n for _ in range(n)]
    for it in interactions:
        mat[idx[it['from']]][idx[it['to']]] = it['weight']
    fig, ax = plt.subplots()
    ax.imshow(mat, cmap='Blues')
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels(actors, rotation=90); ax.set_yticklabels(actors)
    fig.tight_layout()
    buf = io.BytesIO(); fig.savefig(buf, format='png'); plt.close(fig)
    buf.seek(0)
    return PILImage.open(buf)
