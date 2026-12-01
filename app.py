        rows=db_select("transactions",order=("transaction_date",True),limit=2000)
        df=pd.DataFrame(rows)
        current=date.today().replace(day=1)
        previous=(current-timedelta(days=1)).replace(day=1)
        def month_summary(frame, key):
            part=frame[frame["transaction_date"].astype(str).str.startswith(key)] if not frame.empty else pd.DataFrame()
            income=float(part.loc[part["kind"]=="income","amount"].sum()) if not part.empty else 0.0
            expense=float(part.loc[part["kind"]=="expense","amount"].sum()) if not part.empty else 0.0
            return income,expense,income-expense,part
        if not df.empty:
            df["amount"]=pd.to_numeric(df["amount"],errors="coerce").fillna(0)
        ci,ce,cb,cdf=month_summary(df,current.strftime("%Y-%m"))
        pi,pe,pb,pdf=month_summary(df,previous.strftime("%Y-%m"))
        metrics([("Thu tháng này",money(ci),"Giao dịch thu đã ghi nhận."),("Chi tháng này",money(ce),"Giao dịch chi đã ghi nhận."),("Dòng tiền ròng",money(cb),"Thu trừ chi thực tế."),("Tháng trước",money(pb),"Dòng tiền ròng tháng trước.")])
        if not cdf.empty:
            st.markdown("#### Cơ cấu chi tiêu tháng này")
            cat=cdf[cdf["kind"]=="expense"].groupby("category",as_index=False)["amount"].sum().sort_values("amount",ascending=False)
            if not cat.empty: st.dataframe(cat,use_container_width=True,hide_index=True)
        st.markdown("#### Nhận xét và đề xuất cho tháng tới")
        recommendations=[]
        if cb<0: recommendations.append("Dòng tiền tháng này đang âm: rà soát chi tiêu không thiết yếu và xác định khoản có thể hoãn.")
        elif ci>0 and ce/ci>=.8: recommendations.append("Tỷ lệ chi/thu từ 80% trở lên: đặt giới hạn cho 1–2 nhóm chi linh hoạt lớn nhất.")
        elif ci>0: recommendations.append("Dòng tiền đang dương: chuyển một phần thặng dư sang quỹ dự phòng hoặc mục tiêu quan trọng.")
        else: recommendations.append("Chưa có giao dịch thu thực tế trong tháng: hãy cập nhật giao dịch để báo cáo phản ánh đúng tình hình.")
        if pi>0 and ci<pi: recommendations.append("Thu nhập ghi nhận thấp hơn tháng trước: kiểm tra các nguồn thu biến động và chuẩn bị ngân sách thận trọng.")
        if pe>0 and ce>pe: recommendations.append("Chi tiêu cao hơn tháng trước: xem nhóm danh mục tăng mạnh trước khi điều chỉnh toàn bộ ngân sách.")
        for rec in recommendations: st.info(rec)
        st.caption(f"Kỳ so sánh: {current.strftime('%m/%Y')} với {previous.strftime('%m/%Y')}. Nếu tháng chưa kết thúc, số liệu tháng này là tạm thời và có thể thay đổi khi bạn thêm giao dịch.")
        if st.button("Tải báo cáo tháng dạng CSV",type="secondary"):
            export=cdf[[c for c in ["transaction_date","title","kind","category","amount","note"] if c in cdf.columns]]
            st.download_button("Tải CSV",export.to_csv(index=False).encode("utf-8-sig"),file_name=f"financelife_review_{current.strftime('%Y_%m')}.csv",mime="text/csv")
    except Exception as e:
        notify_error("Không tạo được đánh giá tháng",e)

# =========================================================
# PROFILE
# =========================================================
elif page == "⚙️ Hồ sơ & Tài khoản" or page == "👤 Hồ sơ tài chính cá nhân":
    heading("Hồ sơ tài chính cá nhân", "Khai báo thông tin nền một lần. Các công cụ như ngân sách, 50/30/20 và tính giá dịch vụ sẽ tự lấy số liệu ở đây làm mặc định.")
    st.info("Hồ sơ lưu các mức bình quân/ước tính (ví dụ thu nhập trung bình và chi phí cố định). Bạn không cần nhập lại các mức này ở từng công cụ. Riêng giao dịch thu – chi là khoản thực tế theo ngày, nên cần ghi nhận riêng để báo cáo không bị tính trùng.")
    profile_rows=db_select("profiles",filters=[("eq",("user_id",uid))],limit=1)
    profile=profile_rows[0] if profile_rows else {}
    if profile:
        metrics([
            ("Thu nhập bình quân", money(profile.get("monthly_income")), "Được dùng làm mặc định cho công cụ tính toán."),
            ("Chi phí cố định", money(profile.get("fixed_expenses")), "Dùng làm dữ liệu nền cho ngân sách."),
            ("Tiết kiệm hiện có", money(profile.get("savings_balance")), "Được dùng làm số dư ban đầu cho công cụ tiết kiệm."),
        ])
    with st.form("profile_form"):
        st.markdown("#### 1. Thông tin cơ bản")
        c1,c2=st.columns(2)
        with c1:
            display=st.text_input("Tên hiển thị",value=profile.get("display_name",""))
            age_range=st.selectbox("Nhóm tuổi",["Chưa chọn","Dưới 22","22–25","26–30","31–40","41–50","Trên 50"],index=["Chưa chọn","Dưới 22","22–25","26–30","31–40","41–50","Trên 50"].index(profile.get("age_range") or "Chưa chọn"))
            occupation=st.selectbox("Nghề nghiệp",["Chưa chọn","Sinh viên","Nhân viên văn phòng","Freelancer","Creator","Kinh doanh tự do","Chủ doanh nghiệp","Nội trợ","Khác"],index=["Chưa chọn","Sinh viên","Nhân viên văn phòng","Freelancer","Creator","Kinh doanh tự do","Chủ doanh nghiệp","Nội trợ","Khác"].index(profile.get("occupation") or "Chưa chọn"))
        with c2:
            income_source=st.selectbox("Nguồn thu nhập chính",["Chưa chọn","Lương cố định","Freelance / dự án","Kinh doanh","Hoa hồng","Nhiều nguồn thu","Chưa có thu nhập"],index=["Chưa chọn","Lương cố định","Freelance / dự án","Kinh doanh","Hoa hồng","Nhiều nguồn thu","Chưa có thu nhập"].index(profile.get("income_source") or "Chưa chọn"))
            income_stability=st.selectbox("Độ ổn định thu nhập",["Chưa chọn","Ổn định","Biến động nhẹ","Biến động mạnh","Theo mùa / dự án"],index=["Chưa chọn","Ổn định","Biến động nhẹ","Biến động mạnh","Theo mùa / dự án"].index(profile.get("income_stability") or "Chưa chọn"))
            dependents=st.number_input("Số người phụ thuộc tài chính",0,20,int(safe_float(profile.get("dependents"))))
        st.markdown("#### 2. Tình trạng gia đình")
        family_options=["Chưa lập gia đình","Đã lập gia đình","Đang sống cùng gia đình/người thân","Khác","Không muốn cung cấp"]
        current_family=profile.get("family_status") or "Chưa lập gia đình"
        if current_family not in family_options:
            current_family="Chưa lập gia đình"
        family_status=st.selectbox("Bạn đã có gia đình chưa? / Tình trạng gia đình",family_options,index=family_options.index(current_family),help="Thông tin này giúp điều chỉnh phân tích chi phí và nghĩa vụ tài chính cá nhân; không tạo tài khoản chung với người thân.")
        family_cols=st.columns(2)
        with family_cols[0]:
            children_count=st.number_input("Số con (nếu có)",0,15,int(safe_float(profile.get("children_count"))),help="Chỉ dùng làm bối cảnh phân tích, không bắt buộc.")
        with family_cols[1]:
            family_support_monthly=st.number_input("Khoản đóng góp/hỗ trợ gia đình mỗi tháng (VNĐ)",min_value=0.0,value=safe_float(profile.get("family_support_monthly")),step=250000.0,help="Nhập riêng khoản hỗ trợ gia đình; không tính trùng trong chi phí thiết yếu bên dưới.")
        st.markdown("#### 3. Thu nhập và nghĩa vụ tài chính (VNĐ)")
        c1,c2,c3=st.columns(3)
        with c1:
            monthly_income=st.number_input("Thu nhập trung bình/tháng",min_value=0.0,value=safe_float(profile.get("monthly_income")),step=500000.0)
            fixed_expenses=st.number_input("Chi phí thiết yếu cá nhân/tháng (chưa gồm hỗ trợ gia đình)",min_value=0.0,value=safe_float(profile.get("fixed_expenses")),step=250000.0)
        with c2:
            variable_budget=st.number_input("Ngân sách chi linh hoạt/tháng",min_value=0.0,value=safe_float(profile.get("variable_budget")),step=250000.0)
            monthly_debt_payment=st.number_input("Khoản trả nợ/tháng",min_value=0.0,value=safe_float(profile.get("monthly_debt_payment")),step=250000.0)
        with c3:
            debt_balance=st.number_input("Tổng dư nợ hiện tại",min_value=0.0,value=safe_float(profile.get("debt_balance")),step=1000000.0)
            savings_balance=st.number_input("Tiền tiết kiệm hiện có",min_value=0.0,value=safe_float(profile.get("savings_balance")),step=1000000.0)
        emergency_fund=st.number_input("Quỹ dự phòng riêng hiện có",min_value=0.0,value=safe_float(profile.get("emergency_fund")),step=500000.0)
        st.caption("Khoản hỗ trợ gia đình được khai báo riêng ở phần trên. Vì vậy, khi nhập chi phí thiết yếu bên dưới, không cộng lại khoản hỗ trợ gia đình để tránh tính trùng.")
        st.markdown("#### 4. Mục tiêu và khẩu vị tài chính")
        c1,c2=st.columns(2)
        with c1:
            financial_priority=st.selectbox("Mục tiêu ưu tiên",["Chưa chọn","Ổn định chi tiêu","Trả hết nợ","Tạo quỹ khẩn cấp","Mua nhà","Mua xe","Học tập / phát triển nghề nghiệp","Mục tiêu cá nhân khác","Đầu tư dài hạn","Nghỉ hưu sớm"],index=["Chưa chọn","Ổn định chi tiêu","Trả hết nợ","Tạo quỹ khẩn cấp","Mua nhà","Mua xe","Học tập / phát triển nghề nghiệp","Mục tiêu cá nhân khác","Đầu tư dài hạn","Nghỉ hưu sớm"].index(profile.get("financial_priority") or "Chưa chọn"))
            goal_horizon=st.selectbox("Thời hạn mục tiêu",["Chưa chọn","Dưới 1 năm","1–3 năm","3–5 năm","Trên 5 năm"],index=["Chưa chọn","Dưới 1 năm","1–3 năm","3–5 năm","Trên 5 năm"].index(profile.get("goal_horizon") or "Chưa chọn"))
        with c2:
            risk_profile=st.selectbox("Khẩu vị rủi ro",["Chưa chọn","Thận trọng","Cân bằng","Tăng trưởng"],index=["Chưa chọn","Thận trọng","Cân bằng","Tăng trưởng"].index(profile.get("risk_profile") or "Chưa chọn"))
        st.markdown("#### 5. Ảnh cá nhân và ghi chú")
        avatar=st.file_uploader("Ảnh đại diện (PNG/JPG/WEBP)",type=["png","jpg","jpeg","webp"])
        profile_note=st.text_area("Thông tin bổ sung (không bắt buộc)",value=profile.get("profile_note",""),placeholder="Ví dụ: thu nhập thường tăng vào cuối năm, đang tiết kiệm để học thêm...")
        save=st.form_submit_button("Lưu hồ sơ tài chính",type="primary",use_container_width=True)
    if save:
        try:
            avatar_path=upload_private_image(avatar,"avatars") if avatar else profile.get("avatar_path")
            payload={
                "user_id":uid,"display_name":display,"avatar_path":avatar_path,
                "age_range":None if age_range=="Chưa chọn" else age_range,
                "occupation":None if occupation=="Chưa chọn" else occupation,
                "income_source":None if income_source=="Chưa chọn" else income_source,
                "income_stability":None if income_stability=="Chưa chọn" else income_stability,
                "dependents":dependents,"family_status":family_status,
                "children_count":children_count,"family_support_monthly":family_support_monthly,
                "monthly_income":monthly_income,
                "fixed_expenses":fixed_expenses,"variable_budget":variable_budget,
                "monthly_debt_payment":monthly_debt_payment,"debt_balance":debt_balance,
                "savings_balance":savings_balance,"emergency_fund":emergency_fund,
                "financial_priority":None if financial_priority=="Chưa chọn" else financial_priority,
                "goal_horizon":None if goal_horizon=="Chưa chọn" else goal_horizon,
                "risk_profile":None if risk_profile=="Chưa chọn" else risk_profile,
                "profile_note":profile_note
            }
            if profile:
                db_execute("""UPDATE profiles SET display_name=%s, avatar_path=%s, age_range=%s,
                    occupation=%s,income_source=%s,income_stability=%s,dependents=%s,
                    family_status=%s,children_count=%s,family_support_monthly=%s,
                    monthly_income=%s,fixed_expenses=%s,variable_budget=%s,
                    monthly_debt_payment=%s,debt_balance=%s,savings_balance=%s,
                    emergency_fund=%s,financial_priority=%s,goal_horizon=%s,
                    risk_profile=%s,profile_note=%s,updated_at=NOW()
                    WHERE user_id=%s""",
                    [display,avatar_path,payload["age_range"],payload["occupation"],payload["income_source"],
                     payload["income_stability"],dependents,family_status,children_count,family_support_monthly,
                     monthly_income,fixed_expenses,variable_budget,monthly_debt_payment,debt_balance,savings_balance,
                     emergency_fund,payload["financial_priority"],payload["goal_horizon"],payload["risk_profile"],profile_note,uid])
            else:
                db_insert("profiles",payload)
            db_execute("UPDATE users SET display_name=%s WHERE id=%s", [display, uid])
            st.session_state.display_name = display or st.session_state.get("display_name", "")
            st.success("Đã lưu hồ sơ tài chính riêng cho bạn.")
            st.rerun()
        except Exception as e:
            notify_error("Không lưu được hồ sơ",e)
    if profile.get("avatar_path"):
        image_preview(profile["avatar_path"],150)
    st.caption("Bạn đang chỉnh sửa hồ sơ cá nhân hiện tại. Dùng nút ‘Đổi hồ sơ’ ở thanh bên để mở hồ sơ khác.")
    st.caption("Thông tin hồ sơ chỉ phục vụ phân tích cho hồ sơ cá nhân hiện tại.")

st.divider()
st.caption("FINANCELIFE • Quản lý tài chính cá nhân • Streamlit + Turso Cloud (khi đã cấu hình Secrets)")
