SELECT
    date,
    project,
    installer,
    ci,
    count() AS downloads
FROM pypi.pypi
WHERE project IN {projects:Array(String)}
  AND date >= today() - {days:UInt16}
GROUP BY date, project, installer, ci
ORDER BY date, project, installer, ci
