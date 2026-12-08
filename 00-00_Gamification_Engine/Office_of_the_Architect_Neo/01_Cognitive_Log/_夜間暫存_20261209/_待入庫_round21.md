## 第 21 輪｜fetch 錯誤處理限制：伺服器回傳 404 等錯誤狀態時不會 reject Promise，須檢查狀態並拋出錯誤
- 網址：https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch
- 逐字摘句：The fetch() function will reject the promise on some errors, but not if the server responds with an error status like 404...so we also check the response status and throw if it is not ok.
- 核心事實：fetch() 在部分錯誤時會拒絕（reject）Promise，但伺服器回傳如 404 等錯誤狀態時不會拒絕，因此必須另外檢查回應狀態並在非 ok 時拋出錯誤。
