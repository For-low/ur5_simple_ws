# MoveIt Setup Assistant Segmentation Fault – ROS 2 Humble  
**Workspace:** `ur5_simple_ws`

## 🎯 Goal
Set up a **UR5e workcell** (UR5e + table + gripper) using **MoveIt Setup Assistant (MSA)** on **ROS 2 Humble** to generate a MoveIt 2 configuration package.

---

## ✅ Working
- URDF/XACRO files are valid (`check_urdf` passes)  
- Robot model loads correctly using `robot_state_publisher`  
- The workspace builds and sources successfully  

---

## ❌ Problems

### 1. MSA Crash
Running:
```bash
ros2 run moveit_setup_assistant moveit_setup_assistant
```
When selecting the URDF file, the GUI **instantly crashes** with:
```
Segmentation fault (Address not mapped to object [0x1d])
```
Stack trace indicates:
```
rviz_common::properties::PropertyTreeModel::propertyHiddenChanged()
```
This happens during **RViz GUI rendering**, not URDF parsing.

---

### 2. Manual MoveIt Config Also Fails
- Created `simple_workcell_moveit_config` manually  
- Added all required config files:  
  - `srdf`, `kinematics.yaml`, `joint_limits.yaml`, `moveit_controllers.yaml`, etc.  
- Created and tested `demo.launch.py`  

**Result:**  
The launch file runs and opens RViz, but:
- Motion planning panel does not function properly  
- Controllers or fake hardware fail to connect  
- Planning or execution does not complete successfully  

---

## 🧠 Likely Cause
- This appears to be a **known bug** in MoveIt Setup Assistant on **ROS 2 Humble** related to **Qt5.15.3 / RViz property tree rendering**.  
- The segmentation fault occurs inside RViz GUI libraries, not URDF logic.  
- Manual setup issues may be caused by missing or misconfigured ROS 2 controllers or SRDF definitions.

---

## 🧩 What Was Tried
| Attempt | Description | Result |
|----------|--------------|--------|
| 1 | Fixed xacro `arg()` syntax and used proper `xacro:property` | MSA still crashes |
| 2 | Simplified URDF (UR5 + table + box) | Still crashes |
| 3 | Created manual MoveIt config | Launches but not functional |
| 4 | Reinstalled MoveIt + Qt | No change |

---

## 🛠️ Current Status
- **MSA GUI**: Unusable due to segmentation fault  
- **Manual MoveIt config**: Builds and launches but **not fully functional**  
- System: **Ubuntu 22.04**, **ROS 2 Humble**, **MoveIt 2**, **Qt 5.15.3**  

---

## 💡 Next Steps
1. Try the same setup on **ROS 2 Iron or Jazzy** (uses Qt6, fixes GUI bug).  
2. Compare manual config with a known working UR5 MoveIt2 setup (e.g. `ur_moveit_config`).  
3. Double-check controller loading in `demo.launch.py` (ensure `ros2_control_node` and spawners start).  
4. If still broken, file a **MoveIt2 GitHub issue** with the stack trace.  

---

## 🧾 Summary
Your URDF and workspace are valid. The **MoveIt Setup Assistant** crashes due to a **Qt/RViz rendering bug** in ROS 2 Humble.  
Manual configuration builds but fails to execute properly.  
Next logical step: migrate to a newer ROS 2 distro or fix controller configuration manually.
