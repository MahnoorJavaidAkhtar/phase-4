# 🚀 DEPLOY KARNE KE LIYE YEH STEPS FOLLOW KAREIN

## ⚡ QUICK START (5-10 minutes)

### Step 1: PowerShell Administrator Mode Mein Open Karein
1. **Windows Key** press karein
2. Type karein: `PowerShell`
3. **Right-click** karein "Windows PowerShell" par
4. Click karein: **"Run as Administrator"**
5. "Yes" click karein UAC prompt par

### Step 2: Is Folder Mein Jaayein
```powershell
cd D:\phase-04
```

### Step 3: Deployment Script Run Karein
```powershell
.\deploy-hyperv.ps1
```

**Bas itna hi!** Script automatically sab kuch kar degi:
- ✅ Minikube start karega (Hyper-V driver se)
- ✅ Docker images build karega
- ✅ Kubernetes par deploy karega
- ✅ URLs dega access karne ke liye

### Step 4: Application Access Karein
Script complete hone ke baad, browser mein open karne ke liye:
```powershell
minikube service frontend -n todo-app
```

---

## ⏱️ Expected Time
- Minikube start: 2-3 minutes
- Backend build: 2-3 minutes
- Frontend build: 3-5 minutes
- Deployment: 1-2 minutes
- **Total: 8-13 minutes**

---

## ❓ Agar Koi Error Aaye

### Error: "Hyper-V is not enabled"
**Solution:**
1. Control Panel → Programs → Turn Windows features on or off
2. Check "Hyper-V" (all sub-items)
3. Restart computer
4. Script phir se run karein

### Error: "Must be run as Administrator"
**Solution:**
- PowerShell ko Administrator mode mein open karein (Step 1 dekho)

### Error: "Frontend build failed"
**Solution:**
```powershell
# Frontend folder mein jaayein
cd frontend
npm install
cd ..
# Script phir se run karein
.\deploy-hyperv.ps1
```

---

## 📋 Useful Commands (Deployment Ke Baad)

### Pods Check Karein
```powershell
kubectl get pods -n todo-app
```

### Logs Dekhein
```powershell
# Backend logs
kubectl logs -f deployment/backend -n todo-app

# Frontend logs
kubectl logs -f deployment/frontend -n todo-app
```

### Services Check Karein
```powershell
kubectl get svc -n todo-app
```

### Minikube Stop Karein (Jab Kaam Ho Jaaye)
```powershell
minikube stop
```

---

## ✅ Success Indicators

Deployment successful hai agar:
1. Script "Deployment Complete" message show kare
2. `kubectl get pods -n todo-app` mein sab pods "Running" status mein hon
3. Frontend URL browser mein open ho
4. Todo app interface dikhe

---

## 🎯 Final URLs

Script end mein yeh URLs dega:
- **Frontend**: http://127.0.0.1:XXXXX (browser mein open karein)
- **Backend API**: http://127.0.0.1:XXXXX/docs (API documentation)

---

## 📞 Help Needed?

Agar koi step clear nahi hai ya error aa raha hai, mujhe batayein:
1. Error message copy karein
2. Mujhe send karein
3. Main fix kar dunga

**AB JALDI SE DEPLOY KAREIN! 🚀**
