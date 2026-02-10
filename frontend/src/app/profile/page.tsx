"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/store";
import { Navbar } from "@/components/layout/Navbar";
import { formatCurrency } from "@/lib/utils";

type Tab = "profile" | "debts" | "expenses" | "income" | "investments";

export default function ProfilePage() {
  const router = useRouter();
  const { isAuthenticated, setUser } = useAuthStore();
  const [activeTab, setActiveTab] = useState<Tab>("profile");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  // Financial Profile state
  const [profile, setProfile] = useState<any>(null);
  const [profileForm, setProfileForm] = useState({
    monthly_income: "",
    monthly_expenses: "",
    total_debt: "",
    total_savings: "",
    total_investments: "",
    age: "",
    dependents: "0",
    filing_status: "single",
    state_of_residence: "",
    employment_type: "w2",
    target_retirement_age: "65",
    risk_tolerance: "moderate",
  });

  // Data lists
  const [debts, setDebts] = useState<any[]>([]);
  const [expenses, setExpenses] = useState<any[]>([]);
  const [incomeSources, setIncomeSources] = useState<any[]>([]);
  const [investments, setInvestments] = useState<any[]>([]);

  useEffect(() => {
    async function loadAll() {
      try {
        if (!isAuthenticated) {
          const token = localStorage.getItem("access_token");
          if (!token) { router.push("/auth"); return; }
          const user = await api.getProfile();
          setUser(user);
        }

        // Load all data in parallel
        const [profileData, debtsData, expensesData, incomeData, investData] =
          await Promise.allSettled([
            api.getFinancialProfile(),
            api.getDebts(),
            api.getExpenses(),
            api.getIncomeSources(),
            api.getInvestments(),
          ]);

        if (profileData.status === "fulfilled") {
          setProfile(profileData.value);
          const p = profileData.value;
          setProfileForm({
            monthly_income: p.monthly_income?.toString() || "",
            monthly_expenses: p.monthly_expenses?.toString() || "",
            total_debt: p.total_debt?.toString() || "",
            total_savings: p.total_savings?.toString() || "",
            total_investments: p.total_investments?.toString() || "",
            age: p.age?.toString() || "",
            dependents: p.dependents?.toString() || "0",
            filing_status: p.filing_status || "single",
            state_of_residence: p.state_of_residence || "",
            employment_type: p.employment_type || "w2",
            target_retirement_age: p.target_retirement_age?.toString() || "65",
            risk_tolerance: p.risk_tolerance || "moderate",
          });
        }

        if (debtsData.status === "fulfilled") setDebts(debtsData.value);
        if (expensesData.status === "fulfilled") setExpenses(expensesData.value);
        if (incomeData.status === "fulfilled") setIncomeSources(incomeData.value);
        if (investData.status === "fulfilled") setInvestments(investData.value);
      } catch {
        router.push("/auth");
      } finally {
        setLoading(false);
      }
    }
    loadAll();
  }, []);

  async function saveProfile() {
    setSaving(true);
    setMessage("");
    const data = {
      monthly_income: parseFloat(profileForm.monthly_income) || null,
      monthly_expenses: parseFloat(profileForm.monthly_expenses) || null,
      total_debt: parseFloat(profileForm.total_debt) || null,
      total_savings: parseFloat(profileForm.total_savings) || null,
      total_investments: parseFloat(profileForm.total_investments) || null,
      age: parseInt(profileForm.age) || null,
      dependents: parseInt(profileForm.dependents) || 0,
      filing_status: profileForm.filing_status,
      state_of_residence: profileForm.state_of_residence || null,
      employment_type: profileForm.employment_type,
      target_retirement_age: parseInt(profileForm.target_retirement_age) || null,
      risk_tolerance: profileForm.risk_tolerance,
    };

    try {
      if (profile) {
        await api.updateFinancialProfile(data);
      } else {
        await api.createFinancialProfile(data);
      }
      setMessage("Profile saved successfully!");
      setProfile(data);
    } catch (err: any) {
      setMessage("Failed to save profile. Please try again.");
    } finally {
      setSaving(false);
    }
  }

  // Quick add forms
  const [debtForm, setDebtForm] = useState({ label: "", debt_type: "credit_card", balance: "", interest_rate: "", minimum_payment: "" });
  const [expenseForm, setExpenseForm] = useState({ category: "", monthly_amount: "", is_essential: true, is_subscription: false });
  const [incomeForm, setIncomeForm] = useState({ source_type: "", amount: "", frequency: "monthly", is_w2: true, is_1099: false });
  const [investForm, setInvestForm] = useState({ account_type: "brokerage", account_label: "", balance: "", monthly_contribution: "0" });

  async function addDebt() {
    try {
      const item = await api.createDebt({
        ...debtForm,
        balance: parseFloat(debtForm.balance),
        interest_rate: parseFloat(debtForm.interest_rate),
        minimum_payment: parseFloat(debtForm.minimum_payment),
      });
      setDebts([...debts, item]);
      setDebtForm({ label: "", debt_type: "credit_card", balance: "", interest_rate: "", minimum_payment: "" });
    } catch {}
  }

  async function addExpense() {
    try {
      const item = await api.createExpense({
        ...expenseForm,
        monthly_amount: parseFloat(expenseForm.monthly_amount),
      });
      setExpenses([...expenses, item]);
      setExpenseForm({ category: "", monthly_amount: "", is_essential: true, is_subscription: false });
    } catch {}
  }

  async function addIncome() {
    try {
      const item = await api.createIncomeSource({
        ...incomeForm,
        amount: parseFloat(incomeForm.amount),
      });
      setIncomeSources([...incomeSources, item]);
      setIncomeForm({ source_type: "", amount: "", frequency: "monthly", is_w2: true, is_1099: false });
    } catch {}
  }

  async function addInvestment() {
    try {
      const item = await api.createInvestment({
        ...investForm,
        balance: parseFloat(investForm.balance),
        monthly_contribution: parseFloat(investForm.monthly_contribution),
      });
      setInvestments([...investments, item]);
      setInvestForm({ account_type: "brokerage", account_label: "", balance: "", monthly_contribution: "0" });
    } catch {}
  }

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" />
      </div>
    );
  }

  const tabs: { key: Tab; label: string }[] = [
    { key: "profile", label: "Financial Profile" },
    { key: "debts", label: `Debts (${debts.length})` },
    { key: "expenses", label: `Expenses (${expenses.length})` },
    { key: "income", label: `Income (${incomeSources.length})` },
    { key: "investments", label: `Investments (${investments.length})` },
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <main className="mx-auto max-w-4xl px-4 py-8 sm:px-6 lg:px-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">
          Financial Profile
        </h1>
        <p className="text-sm text-gray-500 mb-6">
          Enter your financial data to power AI analysis across all 7 modules
        </p>

        {/* Tabs */}
        <div className="flex gap-1 border-b border-gray-200 mb-6 overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`whitespace-nowrap px-4 py-2.5 text-sm font-medium border-b-2 transition-colors ${
                activeTab === tab.key
                  ? "border-brand-600 text-brand-600"
                  : "border-transparent text-gray-500 hover:text-gray-700"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Profile Tab */}
        {activeTab === "profile" && (
          <div className="card">
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
              <div>
                <label className="label">Monthly Income ($)</label>
                <input type="number" className="input-field mt-1" value={profileForm.monthly_income}
                  onChange={(e) => setProfileForm({ ...profileForm, monthly_income: e.target.value })} placeholder="5000" />
              </div>
              <div>
                <label className="label">Monthly Expenses ($)</label>
                <input type="number" className="input-field mt-1" value={profileForm.monthly_expenses}
                  onChange={(e) => setProfileForm({ ...profileForm, monthly_expenses: e.target.value })} placeholder="3500" />
              </div>
              <div>
                <label className="label">Total Debt ($)</label>
                <input type="number" className="input-field mt-1" value={profileForm.total_debt}
                  onChange={(e) => setProfileForm({ ...profileForm, total_debt: e.target.value })} placeholder="25000" />
              </div>
              <div>
                <label className="label">Total Savings ($)</label>
                <input type="number" className="input-field mt-1" value={profileForm.total_savings}
                  onChange={(e) => setProfileForm({ ...profileForm, total_savings: e.target.value })} placeholder="10000" />
              </div>
              <div>
                <label className="label">Total Investments ($)</label>
                <input type="number" className="input-field mt-1" value={profileForm.total_investments}
                  onChange={(e) => setProfileForm({ ...profileForm, total_investments: e.target.value })} placeholder="50000" />
              </div>
              <div>
                <label className="label">Age</label>
                <input type="number" className="input-field mt-1" value={profileForm.age}
                  onChange={(e) => setProfileForm({ ...profileForm, age: e.target.value })} placeholder="32" />
              </div>
              <div>
                <label className="label">Dependents</label>
                <input type="number" className="input-field mt-1" value={profileForm.dependents}
                  onChange={(e) => setProfileForm({ ...profileForm, dependents: e.target.value })} />
              </div>
              <div>
                <label className="label">Filing Status</label>
                <select className="input-field mt-1" value={profileForm.filing_status}
                  onChange={(e) => setProfileForm({ ...profileForm, filing_status: e.target.value })}>
                  <option value="single">Single</option>
                  <option value="married_jointly">Married Filing Jointly</option>
                  <option value="married_separately">Married Filing Separately</option>
                  <option value="head_of_household">Head of Household</option>
                </select>
              </div>
              <div>
                <label className="label">State</label>
                <input type="text" className="input-field mt-1" maxLength={2} value={profileForm.state_of_residence}
                  onChange={(e) => setProfileForm({ ...profileForm, state_of_residence: e.target.value.toUpperCase() })} placeholder="CA" />
              </div>
              <div>
                <label className="label">Employment Type</label>
                <select className="input-field mt-1" value={profileForm.employment_type}
                  onChange={(e) => setProfileForm({ ...profileForm, employment_type: e.target.value })}>
                  <option value="w2">W-2 Employee</option>
                  <option value="self_employed">Self-Employed</option>
                  <option value="mixed">Mixed (W-2 + 1099)</option>
                  <option value="retired">Retired</option>
                </select>
              </div>
              <div>
                <label className="label">Target Retirement Age</label>
                <input type="number" className="input-field mt-1" value={profileForm.target_retirement_age}
                  onChange={(e) => setProfileForm({ ...profileForm, target_retirement_age: e.target.value })} />
              </div>
              <div>
                <label className="label">Risk Tolerance</label>
                <select className="input-field mt-1" value={profileForm.risk_tolerance}
                  onChange={(e) => setProfileForm({ ...profileForm, risk_tolerance: e.target.value })}>
                  <option value="conservative">Conservative</option>
                  <option value="moderate">Moderate</option>
                  <option value="aggressive">Aggressive</option>
                </select>
              </div>
            </div>

            {message && (
              <div className={`mt-4 rounded-lg p-3 text-sm ${message.includes("success") ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"}`}>
                {message}
              </div>
            )}

            <button onClick={saveProfile} disabled={saving} className="btn-primary mt-6">
              {saving ? "Saving..." : profile ? "Update Profile" : "Create Profile"}
            </button>
          </div>
        )}

        {/* Debts Tab */}
        {activeTab === "debts" && (
          <div className="space-y-4">
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-4">Add Debt</h3>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <input className="input-field" placeholder="Label (e.g., Credit Card 1)" value={debtForm.label}
                  onChange={(e) => setDebtForm({ ...debtForm, label: e.target.value })} />
                <select className="input-field" value={debtForm.debt_type}
                  onChange={(e) => setDebtForm({ ...debtForm, debt_type: e.target.value })}>
                  <option value="credit_card">Credit Card</option>
                  <option value="student_loan">Student Loan</option>
                  <option value="auto_loan">Auto Loan</option>
                  <option value="mortgage">Mortgage</option>
                  <option value="personal_loan">Personal Loan</option>
                  <option value="medical">Medical</option>
                  <option value="other">Other</option>
                </select>
                <input className="input-field" type="number" placeholder="Balance ($)" value={debtForm.balance}
                  onChange={(e) => setDebtForm({ ...debtForm, balance: e.target.value })} />
                <input className="input-field" type="number" step="0.01" placeholder="Interest Rate (%)" value={debtForm.interest_rate}
                  onChange={(e) => setDebtForm({ ...debtForm, interest_rate: e.target.value })} />
                <input className="input-field" type="number" placeholder="Minimum Payment ($)" value={debtForm.minimum_payment}
                  onChange={(e) => setDebtForm({ ...debtForm, minimum_payment: e.target.value })} />
              </div>
              <button onClick={addDebt} className="btn-primary mt-3" disabled={!debtForm.label || !debtForm.balance}>
                Add Debt
              </button>
            </div>
            {debts.map((d) => (
              <div key={d.id} className="card flex items-center justify-between">
                <div>
                  <p className="font-medium text-gray-900">{d.label}</p>
                  <p className="text-sm text-gray-500">{d.debt_type} &middot; {d.interest_rate}% APR</p>
                </div>
                <div className="text-right">
                  <p className="font-bold text-red-600">{formatCurrency(d.balance)}</p>
                  <p className="text-xs text-gray-500">Min: {formatCurrency(d.minimum_payment)}/mo</p>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Expenses Tab */}
        {activeTab === "expenses" && (
          <div className="space-y-4">
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-4">Add Expense</h3>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <input className="input-field" placeholder="Category (e.g., Rent, Netflix)" value={expenseForm.category}
                  onChange={(e) => setExpenseForm({ ...expenseForm, category: e.target.value })} />
                <input className="input-field" type="number" placeholder="Monthly Amount ($)" value={expenseForm.monthly_amount}
                  onChange={(e) => setExpenseForm({ ...expenseForm, monthly_amount: e.target.value })} />
                <label className="flex items-center gap-2 text-sm">
                  <input type="checkbox" checked={expenseForm.is_essential}
                    onChange={(e) => setExpenseForm({ ...expenseForm, is_essential: e.target.checked })} />
                  Essential expense
                </label>
                <label className="flex items-center gap-2 text-sm">
                  <input type="checkbox" checked={expenseForm.is_subscription}
                    onChange={(e) => setExpenseForm({ ...expenseForm, is_subscription: e.target.checked })} />
                  Subscription
                </label>
              </div>
              <button onClick={addExpense} className="btn-primary mt-3" disabled={!expenseForm.category || !expenseForm.monthly_amount}>
                Add Expense
              </button>
            </div>
            {expenses.map((e) => (
              <div key={e.id} className="card flex items-center justify-between">
                <div>
                  <p className="font-medium text-gray-900">{e.category}</p>
                  <div className="flex gap-2 mt-1">
                    {e.is_essential && <span className="rounded-full bg-blue-50 px-2 py-0.5 text-xs text-blue-700">Essential</span>}
                    {e.is_subscription && <span className="rounded-full bg-purple-50 px-2 py-0.5 text-xs text-purple-700">Subscription</span>}
                  </div>
                </div>
                <p className="font-bold text-gray-900">{formatCurrency(e.monthly_amount)}/mo</p>
              </div>
            ))}
          </div>
        )}

        {/* Income Tab */}
        {activeTab === "income" && (
          <div className="space-y-4">
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-4">Add Income Source</h3>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <input className="input-field" placeholder="Source (e.g., Day Job, Freelance)" value={incomeForm.source_type}
                  onChange={(e) => setIncomeForm({ ...incomeForm, source_type: e.target.value })} />
                <input className="input-field" type="number" placeholder="Amount ($)" value={incomeForm.amount}
                  onChange={(e) => setIncomeForm({ ...incomeForm, amount: e.target.value })} />
                <select className="input-field" value={incomeForm.frequency}
                  onChange={(e) => setIncomeForm({ ...incomeForm, frequency: e.target.value })}>
                  <option value="weekly">Weekly</option>
                  <option value="biweekly">Biweekly</option>
                  <option value="monthly">Monthly</option>
                  <option value="annually">Annually</option>
                </select>
                <div className="flex gap-4">
                  <label className="flex items-center gap-2 text-sm">
                    <input type="checkbox" checked={incomeForm.is_w2}
                      onChange={(e) => setIncomeForm({ ...incomeForm, is_w2: e.target.checked })} />
                    W-2
                  </label>
                  <label className="flex items-center gap-2 text-sm">
                    <input type="checkbox" checked={incomeForm.is_1099}
                      onChange={(e) => setIncomeForm({ ...incomeForm, is_1099: e.target.checked })} />
                    1099
                  </label>
                </div>
              </div>
              <button onClick={addIncome} className="btn-primary mt-3" disabled={!incomeForm.source_type || !incomeForm.amount}>
                Add Income Source
              </button>
            </div>
            {incomeSources.map((inc) => (
              <div key={inc.id} className="card flex items-center justify-between">
                <div>
                  <p className="font-medium text-gray-900">{inc.source_type}</p>
                  <p className="text-sm text-gray-500">{inc.frequency} &middot; {inc.is_w2 ? "W-2" : "1099"}</p>
                </div>
                <p className="font-bold text-green-600">{formatCurrency(inc.amount)}</p>
              </div>
            ))}
          </div>
        )}

        {/* Investments Tab */}
        {activeTab === "investments" && (
          <div className="space-y-4">
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-4">Add Investment Account</h3>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <select className="input-field" value={investForm.account_type}
                  onChange={(e) => setInvestForm({ ...investForm, account_type: e.target.value })}>
                  <option value="brokerage">Brokerage</option>
                  <option value="roth_ira">Roth IRA</option>
                  <option value="traditional_ira">Traditional IRA</option>
                  <option value="401k">401(k)</option>
                  <option value="roth_401k">Roth 401(k)</option>
                  <option value="hsa">HSA</option>
                  <option value="529">529 Plan</option>
                  <option value="other">Other</option>
                </select>
                <input className="input-field" placeholder="Account Label" value={investForm.account_label}
                  onChange={(e) => setInvestForm({ ...investForm, account_label: e.target.value })} />
                <input className="input-field" type="number" placeholder="Balance ($)" value={investForm.balance}
                  onChange={(e) => setInvestForm({ ...investForm, balance: e.target.value })} />
                <input className="input-field" type="number" placeholder="Monthly Contribution ($)" value={investForm.monthly_contribution}
                  onChange={(e) => setInvestForm({ ...investForm, monthly_contribution: e.target.value })} />
              </div>
              <button onClick={addInvestment} className="btn-primary mt-3" disabled={!investForm.account_label || !investForm.balance}>
                Add Investment
              </button>
            </div>
            {investments.map((inv) => (
              <div key={inv.id} className="card flex items-center justify-between">
                <div>
                  <p className="font-medium text-gray-900">{inv.account_label}</p>
                  <p className="text-sm text-gray-500">{inv.account_type}</p>
                </div>
                <div className="text-right">
                  <p className="font-bold text-gray-900">{formatCurrency(inv.balance)}</p>
                  <p className="text-xs text-gray-500">+{formatCurrency(inv.monthly_contribution)}/mo</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
