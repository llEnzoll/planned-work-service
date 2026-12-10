-- 1. Ближайшие работы
SELECT id, name, date FROM works WHERE date >= date('now') ORDER BY date, id;
-- 2. Работы продолжительностью более четырёх часов
SELECT name, duration FROM works WHERE duration > 4 ORDER BY duration DESC;
-- 3. Работы и их статусы
SELECT w.name, s.name AS status FROM works w JOIN statuses s ON s.id = w.status_id;
-- 4. Работы и согласования, включая отсутствующие
SELECT w.name, a.approved, a.comment FROM works w LEFT JOIN approvals a ON a.work_id = w.id;
-- 5. Количество работ и общая нагрузка
SELECT COUNT(*) AS work_count, COALESCE(SUM(duration), 0) AS total_hours FROM works;
-- 6. Диапазон и средняя продолжительность
SELECT MIN(duration) AS shortest, MAX(duration) AS longest, AVG(duration) AS average FROM works;
-- 7. Количество работ по статусам
SELECT s.name, COUNT(w.id) AS work_count FROM statuses s LEFT JOIN works w ON w.status_id = s.id GROUP BY s.id;
-- 8. Суммарная нагрузка по датам
SELECT date, SUM(duration) AS total_hours FROM works GROUP BY date ORDER BY date;
-- 9. Дни с нагрузкой более четырёх часов
SELECT date, SUM(duration) AS total_hours FROM works GROUP BY date HAVING SUM(duration) > 4;
-- 10. Несогласованные работы
SELECT w.name, w.date FROM works w LEFT JOIN approvals a ON a.work_id = w.id
WHERE COALESCE(a.approved, 0) = 0 ORDER BY w.date;
-- 11. Самая продолжительная работа для каждого статуса
SELECT s.name, MAX(w.duration) AS longest FROM works w JOIN statuses s ON s.id = w.status_id GROUP BY s.id;
