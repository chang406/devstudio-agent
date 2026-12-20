from storage import load_data, save_data


def success(**data):
    return {"ok": True, "data": data}


def failure(code, message):
    return {"ok": False, "error": {"code": code, "message": message}}


def find(records, record_id):
    return next((record for record in records if record["id"] == record_id), None)


def valid_text(value):
    return isinstance(value, str) and bool(value.strip())


def next_id(records, prefix):
    used = {record["id"] for record in records}
    number = 1
    while f"{prefix}-{number:03d}" in used:
        number += 1
    return f"{prefix}-{number:03d}"


def list_issues(project_id: str, status: str | None = None) -> dict:
    """프로젝트의 이슈 목록을 조회하며 상태를 선택해 필터링할 수 있다."""
    # TODO(Q1): 프로젝트를 확인하고 해당 프로젝트의 이슈를 상태 조건으로 필터링한다.
    data = load_data()
    project = find(data["projects"], project_id)
    if project is None:
        return failure("NOT_FOUND", "등록되지 않은 프로젝트")

    if status is not None and status not in ("TODO", "IN_PROGRESS", "DONE"):
        return failure("INVALID_INPUT", "잘못된 상태 값")

    issues = []
    for issue in data["issues"]:
        if (issue["project_id"] == project_id and
            (status is None or issue["status"] == status)):
            issues.append({
                "id": issue["id"],
                "title": issue["title"],
                "status": issue["status"],
                "priority": issue["priority"]
            })

    return success(issues=issues)


def create_issue(project_id: str, title: str, priority: str) -> dict:
    """프로젝트에 TODO 이슈를 등록한다. 우선순위는 LOW, MEDIUM, HIGH다."""
    # TODO(Q2): 프로젝트·제목·우선순위를 확인하고 TODO 이슈 한 건을 저장한다.
    data = load_data()
    project = find(data["projects"], project_id)
    if project is None:
        return failure("NOT_FOUND", "등록되지 않은 프로젝트")

    if not valid_text(title):
        return failure("INVALID_INPUT", "제목이 비어 있음")

    if priority not in ("HIGH", "MEDIUM", "LOW"):
        return failure("INVALID_INPUT", "잘못된 우선순위")

    new_id = next_id(data["issues"], "ISSUE")
    issue = {
        "id": new_id,
        "project_id": project_id,
        "title": title,
        "status": "TODO",
        "priority": priority
    }

    data["issues"].append(issue)
    save_data(data)
    return success(issue=issue)


def update_issue_status(issue_id: str, new_status: str) -> dict:
    """issue_id로 지정한 이슈 한 건의 상태를 바꾼다. new_status는 TODO, IN_PROGRESS, DONE 중 하나이며, 한 단계씩 순서대로만 변경할 수 있다."""
    data = load_data()
    issue = find(data["issues"], issue_id)
    if issue is None:
        return failure("NOT_FOUND", "이슈가 없습니다.")

    order = ["TODO", "IN_PROGRESS", "DONE"]
    if new_status not in order:
        return failure("INVALID_INPUT", "정의하지 않은 상태입니다.")

    old_status = issue["status"]
    diff = order.index(new_status) - order.index(old_status)

    if diff == 0:
        return success(issue_id=issue_id, old_status=old_status, new_status=new_status)

    if diff != 1:
        return failure("INVALID_TRANSITION", "상태 순서 오류")

    issue["status"] = new_status
    save_data(data)
    return success(issue_id=issue_id, old_status=old_status, new_status=new_status)


DOMAIN_TOOLS = (list_issues, create_issue, update_issue_status)
