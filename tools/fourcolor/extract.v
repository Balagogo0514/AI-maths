(* 從 Gonthier 的 Coq 證明印出資料，給 Python／C++ 程式讀 *)
From mathcomp Require Import all_ssreflect.
From fourcolor Require Import part discharge cfmap quiz cfquiz cfcontract configurations.
Set Printing Width 100000.
Set Printing Depth 1000000.
(* 71 個放電規則（32 條加上變體與鏡像） *)
Redirect "rules" Eval vm_compute in the_drules.
(* 633 種構形的比對樹 *)
Redirect "quizzes" Eval vm_compute in
  [seq (cfsym c, cfquiz c) | c <- (the_configs : seq config)].
(* 633 種構形的收縮邊編號與建構指令 *)
Redirect "configs" Eval vm_compute in
  [seq (cfsym c, cfcontract_ref c, cfprog c) | c <- (the_configs : seq config)].
