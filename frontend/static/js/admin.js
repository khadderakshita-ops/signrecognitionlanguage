async function loadAdmin() {
  const users = await api("/api/admin/users");
  if (!users.ok) return;
  document.getElementById("adminLoginCard").classList.add("d-none");
  document.getElementById("adminPanel").classList.remove("d-none");
  document.getElementById("userBody").innerHTML = users.users.map((u) =>
    `<tr><td>${u.user_id}</td><td>${u.name}</td><td>${u.email}</td><td>${u.created_at}</td></tr>`
  ).join("") || `<tr><td colspan="4">No users yet.</td></tr>`;
  const stats = await api("/api/admin/stats");
  const s = stats.stats || {};
  document.getElementById("statsRow").innerHTML = `
    <div class="col-md-3"><div class="card card-soft p-3"><div class="text-secondary">Users</div><div class="fs-4">${s.registered_users ?? 0}</div></div></div>
    <div class="col-md-3"><div class="card card-soft p-3"><div class="text-secondary">Recognitions</div><div class="fs-4">${s.total_recognitions ?? 0}</div></div></div>
    <div class="col-md-3"><div class="card card-soft p-3"><div class="text-secondary">Signs</div><div class="fs-4">${s.sign_count ?? 0}</div></div></div>
    <div class="col-md-3"><div class="card card-soft p-3"><div class="text-secondary">Saved rows</div><div class="fs-4">${s.total_recognitions ?? 0}</div></div></div>`;
  const signs = await api("/api/signs");
  document.getElementById("signBody").innerHTML = (signs.signs || []).map((sign) => `
    <tr>
      <td>${sign.sign_name}</td>
      <td>${sign.category}</td>
      <td>${sign.language}</td>
      <td>
        <button class="btn btn-sm btn-outline-primary edit-sign" data-id="${sign.sign_id}" type="button">Edit</button>
        <button class="btn btn-sm btn-outline-primary delete-sign" data-id="${sign.sign_id}" type="button">Delete</button>
      </td>
    </tr>`).join("");
  document.querySelectorAll(".delete-sign").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await api(`/api/admin/signs/${btn.dataset.id}`, { method: "DELETE" });
      loadAdmin();
    });
  });
  document.querySelectorAll(".edit-sign").forEach((btn) => {
    btn.addEventListener("click", () => {
      const sign = signs.signs.find((item) => String(item.sign_id) === btn.dataset.id);
      if (!sign) return;
      document.getElementById("signId").value = sign.sign_id;
      document.getElementById("signName").value = sign.sign_name;
      document.getElementById("signMeaning").value = sign.meaning;
      document.getElementById("signCategory").value = sign.category;
      document.getElementById("signImage").value = sign.image_path;
      document.getElementById("signDescription").value = sign.description || "";
    });
  });
}

document.getElementById("adminLoginForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = await api("/api/admin/login", {
    method: "POST",
    body: {
      username: document.getElementById("adminUser").value.trim(),
      password: document.getElementById("adminPass").value,
    },
  });
  if (!data.ok) {
    showAlert(document.getElementById("adminAlert"), data.error || "Admin login failed.");
    return;
  }
  loadAdmin();
});

document.getElementById("signForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = {
    sign_name: document.getElementById("signName").value.trim(),
    meaning: document.getElementById("signMeaning").value.trim(),
    category: document.getElementById("signCategory").value.trim(),
    image_path: document.getElementById("signImage").value.trim(),
    description: document.getElementById("signDescription").value.trim(),
    language: "ISL",
    source: "Admin learning resource",
  };
  const id = document.getElementById("signId").value;
  if (id) {
    await api(`/api/admin/signs/${id}`, { method: "PUT", body: payload });
  } else {
    await api("/api/admin/signs", { method: "POST", body: payload });
  }
  document.getElementById("signForm").reset();
  document.getElementById("signId").value = "";
  loadAdmin();
});

loadAdmin();
